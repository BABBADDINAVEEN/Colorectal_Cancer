import os
import logging
from flask import Flask, render_template, redirect, url_for, flash, request, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, current_user, login_user, logout_user, login_required
from sqlalchemy.orm import DeclarativeBase
from werkzeug.utils import secure_filename
import uuid
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.DEBUG)

# Configure base for SQLAlchemy
class Base(DeclarativeBase):
    pass

# Initialize extensions
db = SQLAlchemy(model_class=Base)

# Create the Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key")

# Configure the database
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///colorectal_detection.db")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}
app.config["UPLOAD_FOLDER"] = os.path.join("static", "uploads")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB max upload size
app.config["ALLOWED_IMAGE_EXTENSIONS"] = {"jpg", "jpeg", "png", "tif", "tiff"}
app.config["ALLOWED_VIDEO_EXTENSIONS"] = {"mp4", "mov"}

# Create uploads folder if it doesn't exist
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

# Initialize extensions with app
db.init_app(app)

# Configure login manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

# Import models after db initialization to avoid circular imports
from models import User, Analysis

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# Import the ML model functionality
from ml_model import predict_colorectal_cancer
from utils import process_image

# Import forms
from forms import LoginForm, RegistrationForm

# Create database tables within app context
with app.app_context():
    db.create_all()

# Routes
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user is None or not user.check_password(form.password.data):
            flash("Invalid email or password", "danger")
            return redirect(url_for("login"))
        
        login_user(user, remember=form.remember_me.data)
        next_page = request.args.get("next")
        if not next_page or not next_page.startswith("/"):
            next_page = url_for("index")
        return redirect(next_page)
    
    return render_template("login.html", form=form)

@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("index"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash("Congratulations, you are now registered! Please login.", "success")
        return redirect(url_for("login"))
    
    return render_template("register.html", form=form)

def allowed_file(filename, allowed_extensions):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions

@app.route("/upload", methods=["GET", "POST"])
@login_required
def upload():
    if request.method == "POST":
        # Check if the post request has the file part
        if "file" not in request.files:
            flash("No file part", "danger")
            return redirect(request.url)
        
        file = request.files["file"]
        
        # If user does not select file, browser also
        # submit an empty part without filename
        if file.filename == "":
            flash("No selected file", "danger")
            return redirect(request.url)
        
        if file and (allowed_file(file.filename, app.config["ALLOWED_IMAGE_EXTENSIONS"]) or 
                     allowed_file(file.filename, app.config["ALLOWED_VIDEO_EXTENSIONS"])):
            # Generate a unique filename
            filename = secure_filename(file.filename)
            ext = filename.rsplit(".", 1)[1].lower()
            unique_filename = f"{uuid.uuid4().hex}.{ext}"
            file_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_filename)
            file.save(file_path)
            
            # Process the file with the ML model
            try:
                if ext in app.config["ALLOWED_IMAGE_EXTENSIONS"]:
                    processed_image = process_image(file_path)
                    results = predict_colorectal_cancer(processed_image)
                    
                    # Create an analysis record
                    analysis = Analysis(
                        user_id=current_user.id,
                        image_path=unique_filename,  # Store just the filename, not the full path
                        detected=results["detection_alert"],
                        confidence=results["confidence"],
                        severity=results["severity"],
                        location=results["location"],
                        size=str(results["size_mm"]) + "mm"
                    )
                    db.session.add(analysis)
                    db.session.commit()
                    
                    # Store the analysis ID in the session
                    session["analysis_id"] = analysis.id
                    
                    return redirect(url_for("results"))
                else:
                    flash("Video processing is currently under development", "info")
                    return redirect(request.url)
            except Exception as e:
                logging.error(f"Error processing file: {e}")
                flash("Error processing the file. Please try again.", "danger")
                return redirect(request.url)
        else:
            flash("File type not allowed", "danger")
            return redirect(request.url)
    
    return render_template("upload.html")

@app.route("/samples")
@login_required
def samples():
    sample_dir = os.path.join("static", "sample_images")
    sample_images = [f for f in os.listdir(sample_dir) if os.path.isfile(os.path.join(sample_dir, f)) and 
                     allowed_file(f, app.config["ALLOWED_IMAGE_EXTENSIONS"])]
    return render_template("samples.html", sample_images=sample_images)

@app.route("/analyze_sample", methods=["POST"])
@login_required
def analyze_sample():
    if "sample_image" not in request.form:
        flash("No sample image selected", "danger")
        return redirect(url_for("samples"))
    
    sample_image = request.form["sample_image"]
    sample_path = os.path.join("static", "sample_images", sample_image)
    
    if not os.path.exists(sample_path):
        flash("Sample image not found", "danger")
        return redirect(url_for("samples"))
    
    try:
        processed_image = process_image(sample_path)
        results = predict_colorectal_cancer(processed_image)
        
        # Create an analysis record
        analysis = Analysis(
            user_id=current_user.id,
            image_path="sample_images/" + sample_image,  # Store the relative path
            detected=results["detection_alert"],
            confidence=results["confidence"],
            severity=results["severity"],
            location=results["location"],
            size=str(results["size_mm"]) + "mm"
        )
        db.session.add(analysis)
        db.session.commit()
        
        # Store the analysis ID in the session
        session["analysis_id"] = analysis.id
        
        return redirect(url_for("results"))
    except Exception as e:
        logging.error(f"Error processing sample image: {e}")
        flash("Error processing the sample image. Please try again.", "danger")
        return redirect(url_for("samples"))

@app.route("/results")
@login_required
def results():
    analysis_id = session.get("analysis_id")
    if not analysis_id:
        flash("No analysis found. Please upload an image first.", "warning")
        return redirect(url_for("upload"))
    
    analysis = Analysis.query.get(analysis_id)
    if not analysis or analysis.user_id != current_user.id:
        flash("Analysis not found or doesn't belong to current user", "danger")
        return redirect(url_for("upload"))
    
    return render_template(
        "results.html", 
        analysis=analysis,
        image_path=analysis.image_path,
        confidence=f"{analysis.confidence:.1f}",
        detected=analysis.detected,
        severity=analysis.severity,
        location=analysis.location,
        size=analysis.size
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

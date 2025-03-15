import os
import numpy as np
from PIL import Image

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'tif', 'tiff'}

def allowed_file(filename):
    """Check if the file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def process_image(file_path):
    """Process image for model input"""
    try:
        # Open image and convert to RGB if needed
        img = Image.open(file_path)
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Resize to model input requirements (224x224 for EfficientNetB4)
        img = img.resize((224, 224))
        
        # Convert to numpy array and normalize
        img_array = np.array(img) / 255.0
        
        return img_array
    except Exception as e:
        raise Exception(f"Error processing image: {str(e)}")

def get_severity_label(score):
    """Convert prediction score to severity label"""
    if score < 0.3:
        return "Low"
    elif score < 0.7:
        return "Moderate"
    else:
        return "High"

def get_location_by_pattern(img_array):
    """Simple mock function to determine location based on image patterns
       In a real scenario, this would use more sophisticated analysis
    """
    # This is a simplified version - real implementation would use proper segmentation
    locations = ["Ascending Colon", "Descending Colon", "Transverse Colon", "Sigmoid Colon", "Rectum"]
    
    # Simplified pattern analysis for demo purposes
    avg_color = np.mean(img_array, axis=(0, 1))
    index = int((avg_color[0] * 5) % 5)
    
    return locations[index]

def estimate_size(confidence):
    """Estimate polyp size based on confidence
       This is a placeholder - in a real system this would use proper measurements
    """
    base_size = 10.0  # baseline size in mm
    variation = confidence * 10  # size varies with confidence
    
    return round(base_size + variation, 1)

def generate_recommendation(confidence, severity):
    """Generate medical recommendation based on analysis"""
    recommendation = "Based on the analysis, "
    
    if confidence < 0.3:
        recommendation += "no immediate action is required. Regular screening schedule is recommended."
    elif confidence < 0.7:
        recommendation += "further examination is recommended. Please consult with a healthcare professional for detailed evaluation and treatment planning."
    else:
        recommendation += "urgent consultation with a specialist is strongly advised. The analysis indicates a high probability of significant findings that require prompt medical attention."
    
    return recommendation

document.addEventListener('DOMContentLoaded', function() {
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('file-input');
    const filePreview = document.getElementById('file-preview');
    const previewContent = document.getElementById('preview-content');
    const removeFileBtn = document.getElementById('remove-file');
    const submitBtn = document.getElementById('submit-btn');
    
    // Disable submit button initially
    submitBtn.disabled = true;
    
    // Handle file input change
    fileInput.addEventListener('change', function(e) {
        handleFiles(this.files);
    });
    
    // Handle dragover event
    dropzone.addEventListener('dragover', function(e) {
        e.preventDefault();
        e.stopPropagation();
        this.classList.add('dropzone-active');
    });
    
    // Handle dragleave event
    dropzone.addEventListener('dragleave', function(e) {
        e.preventDefault();
        e.stopPropagation();
        this.classList.remove('dropzone-active');
    });
    
    // Handle drop event
    dropzone.addEventListener('drop', function(e) {
        e.preventDefault();
        e.stopPropagation();
        this.classList.remove('dropzone-active');
        
        if (e.dataTransfer.files.length) {
            handleFiles(e.dataTransfer.files);
        }
    });
    
    // Handle click on dropzone
    dropzone.addEventListener('click', function() {
        fileInput.click();
    });
    
    // Handle remove file button
    removeFileBtn.addEventListener('click', function() {
        resetFileInput();
    });
    
    function handleFiles(files) {
        if (files.length === 0) return;
        
        const file = files[0];
        const fileType = file.type;
        
        // Check if file is an image or video
        if (fileType.startsWith('image/') || fileType.startsWith('video/')) {
            // Enable submit button
            submitBtn.disabled = false;
            
            // Show file preview
            showFilePreview(file);
        } else {
            alert('Please select an image or video file.');
            resetFileInput();
        }
    }
    
    function showFilePreview(file) {
        // Clear previous preview
        previewContent.innerHTML = '';
        
        // Create preview element based on file type
        if (file.type.startsWith('image/')) {
            const img = document.createElement('img');
            img.src = URL.createObjectURL(file);
            img.onload = function() {
                URL.revokeObjectURL(this.src);
            };
            previewContent.appendChild(img);
        } else if (file.type.startsWith('video/')) {
            const video = document.createElement('video');
            video.src = URL.createObjectURL(file);
            video.controls = true;
            video.onload = function() {
                URL.revokeObjectURL(this.src);
            };
            previewContent.appendChild(video);
        }
        
        // Display file info
        const fileInfo = document.createElement('div');
        fileInfo.className = 'file-info';
        fileInfo.innerHTML = `
            <p><strong>File name:</strong> ${file.name}</p>
            <p><strong>File size:</strong> ${formatFileSize(file.size)}</p>
        `;
        previewContent.appendChild(fileInfo);
        
        // Show preview container
        filePreview.classList.remove('hidden');
    }
    
    function resetFileInput() {
        // Clear file input
        fileInput.value = '';
        
        // Hide preview
        filePreview.classList.add('hidden');
        previewContent.innerHTML = '';
        
        // Disable submit button
        submitBtn.disabled = true;
    }
    
    function formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }
    
    // Add a loading state to the form on submit
    document.getElementById('upload-form').addEventListener('submit', function() {
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing...';
    });
});

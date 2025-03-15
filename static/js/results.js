document.addEventListener('DOMContentLoaded', function() {
    // Handle the download report button
    const downloadReportBtn = document.getElementById('download-report');
    
    if (downloadReportBtn) {
        downloadReportBtn.addEventListener('click', function() {
            generatePDF();
        });
    }
    
    // Function to generate a PDF report
    function generatePDF() {
        // In a real implementation, this would generate a PDF
        // For now, we'll just show an alert
        alert('Report download functionality would be implemented here.');
        
        // In a real application, you could use libraries like jsPDF or 
        // make a request to the server to generate the PDF
    }
    
    // Add animation for results values
    animateConfidenceValues();
    
    function animateConfidenceValues() {
        const detailValues = document.querySelectorAll('.detail-value');
        
        detailValues.forEach(value => {
            value.style.opacity = '0';
            value.style.transform = 'translateY(10px)';
            
            setTimeout(() => {
                value.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
                value.style.opacity = '1';
                value.style.transform = 'translateY(0)';
            }, 300);
        });
    }
});

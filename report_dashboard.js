// Wait for DOM to load completely
document.addEventListener('DOMContentLoaded', function() {
    console.log('Report Dashboard initialized');
    
    // Initialize all event listeners
    initializeEventListeners();
    
    // Load user data from localStorage
    loadUserData();
});

// ==================== INITIALIZATION ====================
function initializeEventListeners() {
    // Form submission handler
    const healthForm = document.getElementById('healthForm');
    if (healthForm) {
        healthForm.addEventListener('submit', handleFormSubmit);
    } else {
        console.error('Health form not found');
    }
    
    // Download button handler
    const downloadBtn = document.getElementById('downloadReportBtn');
    if (downloadBtn) {
        downloadBtn.addEventListener('click', downloadReport);
    } else {
        console.error('Download button not found');
    }
}

// ==================== LOAD USER DATA ====================
function loadUserData() {
    try {
        const savedData = localStorage.getItem('healthUserData');
        
        if (savedData) {
            const userData = JSON.parse(savedData);
            console.log('Loading user data:', userData);
            
            // Auto-fill all form fields
            document.getElementById('name').value = userData.name || '';
            document.getElementById('age').value = userData.age || '';
            document.getElementById('gender').value = userData.gender || '';
            document.getElementById('blood_pressure').value = userData.blood_pressure || '';
            document.getElementById('cholesterol').value = userData.cholesterol || '';
            document.getElementById('blood_sugar').value = userData.blood_sugar || '';
            document.getElementById('heart_rate').value = userData.heart_rate || '';
            document.getElementById('bmi').value = userData.bmi || '';
            
            // Show auto-fill notice
            const notice = document.getElementById('autoFillNotice');
            if (notice) {
                notice.classList.remove('hidden');
            }
            
            showMessage('Health data loaded successfully from your previous session!', 'success');
        } else {
            console.log('No saved user data found');
            showMessage('Please enter your health details in the Risk Prediction page first.', 'info');
        }
    } catch (error) {
        console.error('Error loading data:', error);
        showMessage('Error loading saved data. Please try again.', 'error');
    }
}

// ==================== HANDLE FORM SUBMISSION ====================
async function handleFormSubmit(e) {
    e.preventDefault();
    console.log('Form submitted');
    
    const generateBtn = document.getElementById('generateReportBtn');
    const originalText = generateBtn.innerHTML;
    
    // Show loading state
    generateBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Generating Report...';
    generateBtn.disabled = true;

    // Get form data
    const formData = {
        name: document.getElementById('name').value,
        age: document.getElementById('age').value,
        gender: document.getElementById('gender').value,
        blood_pressure: document.getElementById('blood_pressure').value,
        cholesterol: document.getElementById('cholesterol').value,
        blood_sugar: document.getElementById('blood_sugar').value,
        heart_rate: document.getElementById('heart_rate').value,
        bmi: document.getElementById('bmi').value
    };

    console.log('Form data:', formData);

    // Validate required fields
    if (!formData.name || !formData.age || !formData.gender) {
        showMessage('Please fill in all required fields.', 'error');
        resetButton(generateBtn, originalText);
        return;
    }

    try {
        const response = await fetch('/generate-report', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });

        const data = await response.json();
        console.log('Generate report response:', data);

        if (data.success) {
            displayReport(data.report);
            showMessage('Health report generated successfully!', 'success');
        } else {
            showMessage('Error generating report. Please try again.', 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showMessage('Network error. Please check your connection and try again.', 'error');
    } finally {
        resetButton(generateBtn, originalText);
    }
}

// ==================== RESET BUTTON ====================
function resetButton(button, originalText) {
    button.innerHTML = originalText;
    button.disabled = false;
}

// ==================== DISPLAY REPORT ====================
function displayReport(report) {
    console.log('Displaying report:', report);
    
    // Show report display section
    const reportDisplay = document.getElementById('reportDisplay');
    if (reportDisplay) {
        reportDisplay.classList.remove('hidden');
    }
    
    // Set report date
    const reportDate = document.getElementById('reportDate');
    if (reportDate) {
        reportDate.textContent = `Generated: ${report.generated_date}`;
    }
    
    // Update health score circle
    const score = report.health_score;
    const degrees = (score / 100) * 360;
    const scoreCircle = document.getElementById('scoreCircle');
    if (scoreCircle) {
        scoreCircle.style.background = `conic-gradient(${report.status_color} 0deg ${degrees}deg, #e0e0e0 ${degrees}deg 360deg)`;
    }
    
    // Update health score number
    const healthScore = document.getElementById('healthScore');
    if (healthScore) {
        healthScore.textContent = score;
    }
    
    // Update health status
    const healthStatus = document.getElementById('healthStatus');
    if (healthStatus) {
        healthStatus.innerHTML = `<i class="fas fa-heart" style="color: ${report.status_color}"></i> Health Status: ${report.health_status}`;
    }
    
    // Update details table
    const detailsTable = document.getElementById('detailsTable');
    if (detailsTable) {
        detailsTable.innerHTML = '';
        
        for (const [key, value] of Object.entries(report.user_details)) {
            if (key !== 'chest_pain') {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td><strong>${key.replace('_', ' ').toUpperCase()}</strong></td>
                    <td>${value}</td>
                `;
                detailsTable.appendChild(row);
            }
        }
    }
    
    // Update recommendations list
    const recommendationsList = document.getElementById('recommendationsList');
    if (recommendationsList) {
        recommendationsList.innerHTML = '';
        
        report.recommendations.forEach(rec => {
            const li = document.createElement('li');
            li.innerHTML = `<i class="fas fa-check-circle" style="color: ${report.status_color}"></i> ${rec}`;
            recommendationsList.appendChild(li);
        });
    }

    // Enable download button
    const downloadBtn = document.getElementById('downloadReportBtn');
    if (downloadBtn) {
        downloadBtn.disabled = false;
    }
    
    // Store report data for download
    window.currentReport = report;
    
    // Smooth scroll to report
    setTimeout(() => {
        if (reportDisplay) {
            reportDisplay.scrollIntoView({ 
                behavior: 'smooth',
                block: 'start'
            });
        }
    }, 100);
}

// ==================== DOWNLOAD REPORT ====================
async function downloadReport() {
    console.log('Download button clicked');
    
    if (!window.currentReport) {
        console.log('No report data found');
        showMessage('Please generate a report first.', 'error');
        return;
    }

    const downloadBtn = document.getElementById('downloadReportBtn');
    const originalText = downloadBtn.innerHTML;
    
    // Show loading state
    downloadBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Preparing PDF...';
    downloadBtn.disabled = true;

    try {
        console.log('Sending download request with data:', window.currentReport);
        
        const response = await fetch('/download-report', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(window.currentReport)
        });

        console.log('Download response status:', response.status);

        if (response.ok) {
            // Get the blob from response
            const blob = await response.blob();
            console.log('Received blob size:', blob.size);
            
            // Create download link
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            
            // Generate filename with current date
            const date = new Date();
            const filename = `health_report_${date.getFullYear()}${(date.getMonth()+1).toString().padStart(2,'0')}${date.getDate().toString().padStart(2,'0')}_${date.getHours().toString().padStart(2,'0')}${date.getMinutes().toString().padStart(2,'0')}.pdf`;
            
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            
            // Clean up
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);
            
            console.log('Download initiated');
            showMessage('Report downloaded successfully! Check your downloads folder.', 'success');
        } else {
            const errorText = await response.text();
            console.error('Download failed:', errorText);
            showMessage('Error downloading report. Please try again.', 'error');
        }
    } catch (error) {
        console.error('Download error:', error);
        showMessage('Error downloading report. Please try again.', 'error');
    } finally {
        // Reset button
        downloadBtn.innerHTML = originalText;
        downloadBtn.disabled = false;
    }
}

// ==================== SHOW MESSAGE ====================
function showMessage(text, type) {
    console.log('Message:', type, text);
    
    const messageContainer = document.getElementById('messageContainer');
    if (!messageContainer) {
        console.error('Message container not found');
        return;
    }
    
    // Clear previous messages
    messageContainer.innerHTML = '';
    
    // Create message element
    const messageDiv = document.createElement('div');
    
    let icon = 'fa-info-circle';
    let className = '';
    
    if (type === 'success') {
        icon = 'fa-check-circle';
        className = 'success-message';
    } else if (type === 'error') {
        icon = 'fa-exclamation-circle';
        className = 'error-message';
    } else {
        icon = 'fa-info-circle';
        className = 'auto-fill-notice';
    }
    
    messageDiv.className = className;
    messageDiv.innerHTML = `<i class="fas ${icon}"></i><p>${text}</p>`;
    
    messageContainer.appendChild(messageDiv);
    
    // Auto hide after 5 seconds for success messages
    if (type === 'success') {
        setTimeout(() => {
            if (messageDiv.parentNode) {
                messageDiv.style.animation = 'fadeOut 0.5s ease';
                setTimeout(() => {
                    if (messageDiv.parentNode) {
                        messageDiv.remove();
                    }
                }, 500);
            }
        }, 5000);
    }
}

// Add fadeOut animation dynamically
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeOut {
        from { opacity: 1; transform: translateX(0); }
        to { opacity: 0; transform: translateX(20px); }
    }
`;
document.head.appendChild(style);
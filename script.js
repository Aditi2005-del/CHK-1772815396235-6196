// Disease Prediction Form Handler
document.addEventListener('DOMContentLoaded', function() {
    const riskForm = document.getElementById('riskForm');
    if (riskForm) {
        riskForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = {
                age: document.getElementById('age').value,
                gender: document.getElementById('gender').value,
                blood_pressure: document.getElementById('blood_pressure').value,
                cholesterol: document.getElementById('cholesterol').value,
                blood_sugar: document.getElementById('blood_sugar').value,
                heart_rate: document.getElementById('heart_rate').value,
                bmi: document.getElementById('bmi').value,
                chest_pain: document.getElementById('chest_pain').value
            };
            
            try {
                const response = await fetch('/predict-disease', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(formData)
                });
                
                const data = await response.json();
                
                if (data.success) {
                    // Update risk meter
                    const riskCircle = document.getElementById('riskCircle');
                    const percentage = data.risk_score;
                    const degrees = (percentage / 100) * 360;
                    
                    riskCircle.style.background = `conic-gradient(#ff6b6b 0deg ${degrees}deg, #e0e0e0 ${degrees}deg 360deg)`;
                    
                    document.getElementById('riskPercentage').textContent = percentage + '%';
                    document.getElementById('riskLevel').textContent = data.risk_level + ' Risk';
                    
                    // Update recommendations
                    const recommendationList = document.getElementById('recommendationList');
                    recommendationList.innerHTML = '';
                    
                    data.recommendations.forEach(rec => {
                        const li = document.createElement('li');
                        li.innerHTML = `<i class="fas fa-check-circle"></i> ${rec}`;
                        recommendationList.appendChild(li);
                    });
                    
                    document.getElementById('resultSection').style.display = 'block';
                    
                    // Scroll to results
                    document.getElementById('resultSection').scrollIntoView({ behavior: 'smooth' });
                }
            } catch (error) {
                console.error('Error:', error);
                alert('An error occurred. Please try again.');
            }
        });
    }
    
    // Symptom Checker
    const symptomItems = document.querySelectorAll('.symptom-item');
    const selectedSymptoms = new Set();
    const selectedTags = document.getElementById('selectedTags');
    const selectedCount = document.getElementById('selectedCount');
    const checkSymptomsBtn = document.getElementById('checkSymptomsBtn');
    
    if (symptomItems.length > 0) {
        symptomItems.forEach(item => {
            item.addEventListener('click', function() {
                const symptom = this.dataset.symptom;
                
                if (selectedSymptoms.has(symptom)) {
                    selectedSymptoms.delete(symptom);
                    this.classList.remove('selected');
                } else {
                    selectedSymptoms.add(symptom);
                    this.classList.add('selected');
                }
                
                updateSelectedSymptoms();
            });
        });
    }
    
    function updateSelectedSymptoms() {
        selectedTags.innerHTML = '';
        selectedSymptoms.forEach(symptom => {
            const tag = document.createElement('span');
            tag.className = 'selected-tag';
            tag.innerHTML = `${symptom} <i class="fas fa-times" onclick="removeSymptom('${symptom}')"></i>`;
            selectedTags.appendChild(tag);
        });
        
        selectedCount.textContent = selectedSymptoms.size;
        checkSymptomsBtn.disabled = selectedSymptoms.size === 0;
    }
    
    window.removeSymptom = function(symptom) {
        selectedSymptoms.delete(symptom);
        document.querySelector(`[data-symptom="${symptom}"]`).classList.remove('selected');
        updateSelectedSymptoms();
    };
    
    // Symptom Search
    const symptomSearch = document.getElementById('symptomSearch');
    if (symptomSearch) {
        symptomSearch.addEventListener('input', function() {
            const searchTerm = this.value.toLowerCase();
            
            symptomItems.forEach(item => {
                const symptom = item.dataset.symptom.toLowerCase();
                if (symptom.includes(searchTerm)) {
                    item.style.display = 'flex';
                } else {
                    item.style.display = 'none';
                }
            });
        });
    }
    
    // Check Symptoms Button
    if (checkSymptomsBtn) {
        checkSymptomsBtn.addEventListener('click', async function() {
            const symptoms = Array.from(selectedSymptoms);
            
            try {
                const response = await fetch('/check-symptoms', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ symptoms: symptoms })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    displayResults(data.matches);
                }
            } catch (error) {
                console.error('Error:', error);
            }
        });
    }
    
    function displayResults(matches) {
        const resultsDiv = document.getElementById('symptomResults');
        const resultsList = document.getElementById('resultsList');
        
        resultsList.innerHTML = '';
        
        matches.forEach(match => {
            const card = document.createElement('div');
            card.className = 'disease-card';
            
            const confidenceColor = match.confidence > 70 ? '#ff6b6b' : 
                                   match.confidence > 40 ? '#f39c12' : '#4a90e2';
            
            card.innerHTML = `
                <div class="disease-header">
                    <h3>${match.disease}</h3>
                    <span class="confidence" style="background: ${confidenceColor}">
                        ${match.confidence}% Match
                    </span>
                </div>
                
                <div class="disease-section">
                    <h4><i class="fas fa-notes-medical"></i> Common Symptoms:</h4>
                    <p>${match.symptoms.join(', ')}</p>
                </div>
                
                <div class="disease-section">
                    <h4><i class="fas fa-lightbulb"></i> Personalized Tips:</h4>
                    <ul>
                        ${match.tips.map(tip => `<li>${tip}</li>`).join('')}
                    </ul>
                </div>
                
                <div class="disease-section">
                    <h4><i class="fas fa-utensils"></i> Recommended Diet:</h4>
                    <ul>
                        ${match.diet.map(item => `<li>${item}</li>`).join('')}
                    </ul>
                </div>
                
                <div class="disease-section">
                    <h4><i class="fas fa-pills"></i> Recommended Medicines:</h4>
                    <div class="medicines-grid">
                        ${match.medicines.map(med => `
                            <a href="${med.link}" target="_blank" class="medicine-link" title="Click to buy">
                                <i class="fas fa-capsules"></i>
                                ${med.name}
                            </a>
                        `).join('')}
                    </div>
                </div>
            `;
            
            resultsList.appendChild(card);
        });
        
        resultsDiv.style.display = 'block';
        resultsDiv.scrollIntoView({ behavior: 'smooth' });
    }
    
    // Chatbot
    const chatMessages = document.getElementById('chatMessages');
    const questionBtns = document.querySelectorAll('.question-btn');
    
    if (questionBtns.length > 0) {
        questionBtns.forEach(btn => {
            btn.addEventListener('click', async function() {
                const question = this.textContent;
                
                // Add user message
                addMessage(question, 'user');
                
                try {
                    const response = await fetch('/chat', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify({ question: question })
                    });
                    
                    const data = await response.json();
                    
                    // Add bot response
                    setTimeout(() => {
                        addMessage(data.response, 'bot');
                    }, 500);
                } catch (error) {
                    console.error('Error:', error);
                }
            });
        });
    }
    
    function addMessage(text, sender) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}`;
        
        const content = document.createElement('div');
        content.className = 'message-content';
        content.textContent = text;
        
        messageDiv.appendChild(content);
        chatMessages.appendChild(messageDiv);
        
        // Scroll to bottom
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
    
    // Report Generation
    const generateReportBtn = document.getElementById('generateReportBtn');
    if (generateReportBtn) {
        generateReportBtn.addEventListener('click', async function() {
            // Collect all user data from session/localStorage
            const userData = {
                // Add user data collection logic here
            };
            
            try {
                const response = await fetch('/generate-report', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(userData)
                });
                
                const data = await response.json();
                
                if (data.success) {
                    displayReport(data.report);
                }
            } catch (error) {
                console.error('Error:', error);
            }
        });
    }
    
    function displayReport(report) {
        const reportModal = document.createElement('div');
        reportModal.className = 'report-modal';
        
        reportModal.innerHTML = `
            <div class="report-content">
                <h2>Health Report</h2>
                <p class="report-date">Generated: ${report.generated_date}</p>
                
                <div class="health-score">
                    <div class="score-circle" style="background: conic-gradient(#4caf50 0deg ${report.health_score * 3.6}deg, #e0e0e0 ${report.health_score * 3.6}deg 360deg)">
                        <div class="score-inner">
                            <span class="score-number">${report.health_score}</span>
                            <span class="score-label">Health Score</span>
                        </div>
                    </div>
                </div>
                
                <div class="report-section">
                    <h3>User Details</h3>
                    <table>
                        ${Object.entries(report.user_details).map(([key, value]) => `
                            <tr>
                                <td><strong>${key.replace('_', ' ')}:</strong></td>
                                <td>${value}</td>
                            </tr>
                        `).join('')}
                    </table>
                </div>
                
                <div class="report-section">
                    <h3>Recommendations</h3>
                    <ul>
                        ${report.recommendations.map(rec => `<li>${rec}</li>`).join('')}
                    </ul>
                </div>
                
                <button onclick="downloadReport()" class="download-btn">
                    <i class="fas fa-download"></i> Download Report
                </button>
                
                <button onclick="this.parentElement.parentElement.remove()" class="close-btn">
                    <i class="fas fa-times"></i>
                </button>
            </div>
        `;
        
        document.body.appendChild(reportModal);
    }
    
    window.downloadReport = function() {
        // Create PDF or text file download
        const reportContent = document.querySelector('.report-content').innerText;
        const blob = new Blob([reportContent], { type: 'text/plain' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'health-report.txt';
        a.click();
    };
});
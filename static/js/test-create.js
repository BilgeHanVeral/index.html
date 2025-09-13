// Test Creation JavaScript

let questions = [];
let currentEditingIndex = -1;

document.addEventListener('DOMContentLoaded', function() {
    initializeTestCreate();
});

function initializeTestCreate() {
    // Department change handler
    document.getElementById('department_id').addEventListener('change', loadPositions);
    
    // Question type change handler
    document.getElementById('questionType').addEventListener('change', toggleQuestionOptions);
    
    // Button handlers
    document.getElementById('addQuestionBtn').addEventListener('click', openQuestionModal);
    document.getElementById('generateQuestionsBtn').addEventListener('click', openAIGeneratorModal);
    document.getElementById('saveQuestionBtn').addEventListener('click', saveQuestion);
    document.getElementById('generateAIQuestionsBtn').addEventListener('click', generateAIQuestions);
    
    // Form submission
    document.getElementById('testCreateForm').addEventListener('submit', submitTest);
    
    // Auto-save draft
    setInterval(autoSaveDraft, 60000); // Every minute
    
    updateStatistics();
}

// Load positions based on selected department
async function loadPositions() {
    const departmentId = document.getElementById('department_id').value;
    const positionSelect = document.getElementById('position_id');
    
    positionSelect.innerHTML = '<option value="">Yükleniyor...</option>';
    
    if (!departmentId) {
        positionSelect.innerHTML = '<option value="">Önce departman seçiniz</option>';
        return;
    }
    
    try {
        const response = await fetch(`/api/positions/${departmentId}`);
        const positions = await response.json();
        
        positionSelect.innerHTML = '<option value="">Seçiniz...</option>';
        positions.forEach(position => {
            positionSelect.innerHTML += `<option value="${position.id}">${position.name}</option>`;
        });
    } catch (error) {
        console.error('Error loading positions:', error);
        positionSelect.innerHTML = '<option value="">Hata oluştu</option>';
        HR_TEST_SYSTEM.showAlert('Pozisyonlar yüklenirken hata oluştu', 'danger');
    }
}

// Toggle question options based on type
function toggleQuestionOptions() {
    const questionType = document.getElementById('questionType').value;
    const multipleChoiceOptions = document.getElementById('multipleChoiceOptions');
    const correctAnswerInput = document.getElementById('correctAnswer');
    
    if (questionType === 'multiple_choice') {
        multipleChoiceOptions.style.display = 'block';
        correctAnswerInput.placeholder = 'A, B, C veya D';
        correctAnswerInput.setAttribute('pattern', '[A-Da-d]');
    } else if (questionType === 'yes_no') {
        multipleChoiceOptions.style.display = 'none';
        correctAnswerInput.placeholder = 'Evet veya Hayır';
        correctAnswerInput.removeAttribute('pattern');
    } else {
        multipleChoiceOptions.style.display = 'none';
        correctAnswerInput.placeholder = 'Doğru cevabı girin';
        correctAnswerInput.removeAttribute('pattern');
    }
}

// Open question modal
function openQuestionModal(editIndex = -1) {
    currentEditingIndex = editIndex;
    const modal = new bootstrap.Modal(document.getElementById('questionModal'));
    
    if (editIndex >= 0) {
        // Edit existing question
        const question = questions[editIndex];
        document.getElementById('questionIndex').value = editIndex;
        document.getElementById('questionText').value = question.question_text;
        document.getElementById('questionType').value = question.question_type;
        document.getElementById('correctAnswer').value = question.correct_answer;
        document.getElementById('questionPoints').value = question.points || 1;
        document.getElementById('questionExplanation').value = question.explanation || '';
        
        if (question.question_type === 'multiple_choice' && question.options) {
            const options = typeof question.options === 'string' ? JSON.parse(question.options) : question.options;
            document.getElementById('optionA').value = options.A || '';
            document.getElementById('optionB').value = options.B || '';
            document.getElementById('optionC').value = options.C || '';
            document.getElementById('optionD').value = options.D || '';
        }
        
        toggleQuestionOptions();
        document.querySelector('#questionModal .modal-title').textContent = 'Soru Düzenle';
    } else {
        // Add new question
        document.getElementById('questionForm').reset();
        document.getElementById('questionIndex').value = '';
        document.getElementById('questionPoints').value = 1;
        document.querySelector('#questionModal .modal-title').textContent = 'Soru Ekle';
        toggleQuestionOptions();
    }
    
    modal.show();
}

// Save question
function saveQuestion() {
    const form = document.getElementById('questionForm');
    if (!form.checkValidity()) {
        form.classList.add('was-validated');
        return;
    }
    
    const questionData = {
        question_text: document.getElementById('questionText').value,
        question_type: document.getElementById('questionType').value,
        correct_answer: document.getElementById('correctAnswer').value,
        points: parseInt(document.getElementById('questionPoints').value) || 1,
        explanation: document.getElementById('questionExplanation').value
    };
    
    // Add options for multiple choice
    if (questionData.question_type === 'multiple_choice') {
        questionData.options = {
            A: document.getElementById('optionA').value,
            B: document.getElementById('optionB').value,
            C: document.getElementById('optionC').value,
            D: document.getElementById('optionD').value
        };
    }
    
    if (currentEditingIndex >= 0) {
        // Update existing question
        questions[currentEditingIndex] = questionData;
    } else {
        // Add new question
        questions.push(questionData);
    }
    
    renderQuestions();
    updateStatistics();
    
    // Close modal
    bootstrap.Modal.getInstance(document.getElementById('questionModal')).hide();
    
    HR_TEST_SYSTEM.showAlert('Soru başarıyla kaydedildi', 'success');
}

// Render questions list
function renderQuestions() {
    const container = document.getElementById('questionsContainer');
    
    if (questions.length === 0) {
        container.innerHTML = `
            <div class="text-center py-4 text-muted">
                <i class="fas fa-question-circle fa-3x mb-3"></i>
                <h5>Henüz soru eklenmedi</h5>
                <p>Test için sorular eklemek üzere "Soru Ekle" butonunu kullanın</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = questions.map((question, index) => `
        <div class="card mb-3">
            <div class="card-header d-flex justify-content-between align-items-center">
                <div>
                    <span class="badge bg-primary me-2">${index + 1}</span>
                    <span class="badge bg-secondary">
                        ${getQuestionTypeLabel(question.question_type)}
                    </span>
                    <span class="badge bg-info ms-2">${question.points} Puan</span>
                </div>
                <div>
                    <button type="button" class="btn btn-sm btn-outline-primary me-1" 
                            onclick="openQuestionModal(${index})">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button type="button" class="btn btn-sm btn-outline-danger" 
                            onclick="deleteQuestion(${index})">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
            <div class="card-body">
                <p class="mb-2">${question.question_text}</p>
                
                ${question.question_type === 'multiple_choice' ? `
                    <div class="row">
                        ${Object.entries(question.options || {}).map(([key, value]) => 
                            `<div class="col-md-6 mb-1">
                                <span class="badge bg-light text-dark me-1">${key})</span>
                                ${value}
                                ${key === question.correct_answer ? '<i class="fas fa-check text-success ms-1"></i>' : ''}
                            </div>`
                        ).join('')}
                    </div>
                ` : `
                    <div class="mt-2">
                        <strong>Doğru Cevap:</strong> 
                        <span class="text-success">${question.correct_answer}</span>
                    </div>
                `}
                
                ${question.explanation ? `
                    <div class="mt-2">
                        <small class="text-muted">
                            <i class="fas fa-info-circle me-1"></i>
                            ${question.explanation}
                        </small>
                    </div>
                ` : ''}
            </div>
        </div>
    `).join('');
}

// Delete question
function deleteQuestion(index) {
    if (confirm('Bu soruyu silmek istediğinizden emin misiniz?')) {
        questions.splice(index, 1);
        renderQuestions();
        updateStatistics();
        HR_TEST_SYSTEM.showAlert('Soru silindi', 'info');
    }
}

// Get question type label
function getQuestionTypeLabel(type) {
    const labels = {
        'multiple_choice': 'Çoktan Seçmeli',
        'fill_blank': 'Boşluk Doldurma',
        'yes_no': 'Evet/Hayır',
        'case_study': 'Vaka Analizi'
    };
    return labels[type] || type;
}

// Update statistics
function updateStatistics() {
    const stats = {
        total: questions.length,
        multiple_choice: 0,
        fill_blank: 0,
        yes_no: 0,
        case_study: 0,
        totalPoints: 0
    };
    
    questions.forEach(question => {
        stats[question.question_type]++;
        stats.totalPoints += question.points || 1;
    });
    
    document.getElementById('totalQuestions').textContent = stats.total;
    document.getElementById('multipleChoiceCount').textContent = stats.multiple_choice;
    document.getElementById('fillBlankCount').textContent = stats.fill_blank;
    document.getElementById('yesNoCount').textContent = stats.yes_no;
    document.getElementById('caseStudyCount').textContent = stats.case_study;
    document.getElementById('totalPoints').textContent = stats.totalPoints;
}

// Open AI Generator Modal
function openAIGeneratorModal() {
    const modal = new bootstrap.Modal(document.getElementById('aiGeneratorModal'));
    modal.show();
}

// Generate AI Questions
async function generateAIQuestions() {
    const topic = document.getElementById('aiTopic').value;
    const count = document.getElementById('aiQuestionCount').value;
    const difficulty = document.getElementById('aiDifficulty').value;
    const questionType = document.getElementById('aiQuestionType').value;
    
    if (!topic.trim()) {
        HR_TEST_SYSTEM.showAlert('Lütfen bir konu girin', 'warning');
        return;
    }
    
    const generateBtn = document.getElementById('generateAIQuestionsBtn');
    const originalText = generateBtn.innerHTML;
    generateBtn.disabled = true;
    generateBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Üretiliyor...';
    
    try {
        const response = await fetch('/api/generate-questions', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: JSON.stringify({
                topic: topic,
                count: parseInt(count),
                difficulty: difficulty,
                question_type: questionType
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            // Add generated questions to the list
            questions.push(...data.questions);
            renderQuestions();
            updateStatistics();
            
            // Close modal
            bootstrap.Modal.getInstance(document.getElementById('aiGeneratorModal')).hide();
            
            HR_TEST_SYSTEM.showAlert(data.message, 'success');
        } else {
            HR_TEST_SYSTEM.showAlert(data.error || 'Soru üretiminde hata oluştu', 'danger');
        }
    } catch (error) {
        console.error('AI Generation error:', error);
        HR_TEST_SYSTEM.showAlert('Soru üretiminde hata oluştu', 'danger');
    } finally {
        generateBtn.disabled = false;
        generateBtn.innerHTML = originalText;
    }
}

// Submit test
async function submitTest(e) {
    e.preventDefault();
    
    if (questions.length === 0) {
        HR_TEST_SYSTEM.showAlert('En az bir soru eklemelisiniz', 'warning');
        return;
    }
    
    const form = e.target;
    if (!form.checkValidity()) {
        form.classList.add('was-validated');
        return;
    }
    
    const submitBtn = document.getElementById('saveTestBtn');
    const originalText = submitBtn.innerHTML;
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Kaydediliyor...';
    
    const formData = new FormData(form);
    formData.append('questions', JSON.stringify(questions));
    
    try {
        const response = await fetch(form.action, {
            method: 'POST',
            body: formData,
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            HR_TEST_SYSTEM.showAlert(data.message, 'success');
            setTimeout(() => {
                window.location.href = data.redirect;
            }, 1500);
        } else {
            HR_TEST_SYSTEM.showAlert(data.error || 'Test kaydedilirken hata oluştu', 'danger');
        }
    } catch (error) {
        console.error('Test submission error:', error);
        HR_TEST_SYSTEM.showAlert('Test kaydedilirken hata oluştu', 'danger');
    } finally {
        submitBtn.disabled = false;
        submitBtn.innerHTML = originalText;
    }
}

// Auto-save draft
function autoSaveDraft() {
    const testData = {
        title: document.getElementById('title').value,
        description: document.getElementById('description').value,
        sector_id: document.getElementById('sector_id').value,
        department_id: document.getElementById('department_id').value,
        position_id: document.getElementById('position_id').value,
        difficulty_level: document.getElementById('difficulty_level').value,
        duration_minutes: document.getElementById('duration_minutes').value,
        passing_score: document.getElementById('passing_score').value,
        expiry_days: document.getElementById('expiry_days').value,
        is_public: document.getElementById('is_public').checked,
        questions: questions
    };
    
    // Save to localStorage
    localStorage.setItem('test_draft', JSON.stringify(testData));
}

// Load draft
function loadDraft() {
    const draft = localStorage.getItem('test_draft');
    if (draft && confirm('Kaydedilmiş taslak bulundu. Yüklemek ister misiniz?')) {
        try {
            const testData = JSON.parse(draft);
            
            // Fill form fields
            Object.keys(testData).forEach(key => {
                const element = document.getElementById(key);
                if (element) {
                    if (element.type === 'checkbox') {
                        element.checked = testData[key];
                    } else {
                        element.value = testData[key];
                    }
                }
            });
            
            // Load questions
            if (testData.questions) {
                questions = testData.questions;
                renderQuestions();
                updateStatistics();
            }
            
            // Load positions if department is selected
            if (testData.department_id) {
                loadPositions().then(() => {
                    if (testData.position_id) {
                        document.getElementById('position_id').value = testData.position_id;
                    }
                });
            }
            
            HR_TEST_SYSTEM.showAlert('Taslak yüklendi', 'info');
        } catch (error) {
            console.error('Error loading draft:', error);
        }
    }
}

// Clear draft
function clearDraft() {
    localStorage.removeItem('test_draft');
}

// Load draft on page load
document.addEventListener('DOMContentLoaded', function() {
    setTimeout(loadDraft, 1000);
});

// Clear draft on successful submission
window.addEventListener('beforeunload', function() {
    // Only clear if form is being submitted
    if (document.getElementById('testCreateForm').classList.contains('submitting')) {
        clearDraft();
    }
});

// Preview test
function previewTest() {
    if (questions.length === 0) {
        HR_TEST_SYSTEM.showAlert('Önizleme için en az bir soru eklemelisiniz', 'warning');
        return;
    }
    
    const previewWindow = window.open('', '_blank', 'width=800,height=600,scrollbars=yes');
    const previewContent = generatePreviewHTML();
    previewWindow.document.write(previewContent);
    previewWindow.document.close();
}

// Generate preview HTML
function generatePreviewHTML() {
    const title = document.getElementById('title').value || 'Test Önizleme';
    const description = document.getElementById('description').value;
    const duration = document.getElementById('duration_minutes').value;
    
    return `
        <!DOCTYPE html>
        <html>
        <head>
            <title>${title} - Önizleme</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        </head>
        <body class="bg-light">
            <div class="container py-4">
                <div class="card">
                    <div class="card-header">
                        <h3>${title}</h3>
                        ${description ? `<p class="mb-0 text-muted">${description}</p>` : ''}
                        <small class="text-muted">Süre: ${duration} dakika | ${questions.length} soru</small>
                    </div>
                    <div class="card-body">
                        ${questions.map((question, index) => `
                            <div class="mb-4 pb-3 border-bottom">
                                <h6>${index + 1}. ${question.question_text}</h6>
                                
                                ${question.question_type === 'multiple_choice' ? `
                                    <div class="mt-2">
                                        ${Object.entries(question.options || {}).map(([key, value]) => 
                                            `<div class="form-check">
                                                <input class="form-check-input" type="radio" disabled>
                                                <label class="form-check-label">${key}) ${value}</label>
                                            </div>`
                                        ).join('')}
                                    </div>
                                ` : question.question_type === 'yes_no' ? `
                                    <div class="mt-2">
                                        <div class="form-check form-check-inline">
                                            <input class="form-check-input" type="radio" disabled>
                                            <label class="form-check-label">Evet</label>
                                        </div>
                                        <div class="form-check form-check-inline">
                                            <input class="form-check-input" type="radio" disabled>
                                            <label class="form-check-label">Hayır</label>
                                        </div>
                                    </div>
                                ` : `
                                    <div class="mt-2">
                                        <input type="text" class="form-control" placeholder="Cevabınızı buraya yazın..." disabled>
                                    </div>
                                `}
                                
                                <small class="text-muted">(${question.points} puan)</small>
                            </div>
                        `).join('')}
                    </div>
                </div>
            </div>
        </body>
        </html>
    `;
}

// Add preview button handler
document.getElementById('previewTestBtn').addEventListener('click', previewTest);
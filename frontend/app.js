// API Configuration
const API_BASE_URL = 'http://localhost:8000/api';

// Global state
let currentUser = null;
let questions = [];
let currentQuestionIndex = 0;
let userAnswers = {};
let timerInterval = null;
let startTime = null;
let elapsedSeconds = 0;

// DOM Elements
const loginScreen = document.getElementById('login-screen');
const adminScreen = document.getElementById('admin-screen');
const startScreen = document.getElementById('start-screen');
const quizScreen = document.getElementById('quiz-screen');
const resultsScreen = document.getElementById('results-screen');
const loading = document.getElementById('loading');


function init() {
    
    document.getElementById('login-btn').addEventListener('click', handleLogin);
    document.getElementById('password').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleLogin();
    });
    
    
    document.getElementById('admin-logout-btn').addEventListener('click', logout);
    document.getElementById('show-add-form-btn').addEventListener('click', showAddForm);
    document.getElementById('save-question-btn').addEventListener('click', saveQuestion);
    document.getElementById('cancel-form-btn').addEventListener('click', hideQuestionForm);
    
    
    document.getElementById('logout-btn').addEventListener('click', logout);
    document.getElementById('start-btn').addEventListener('click', startQuiz);
    document.getElementById('prev-btn').addEventListener('click', previousQuestion);
    document.getElementById('next-btn').addEventListener('click', nextQuestion);
    document.getElementById('submit-btn').addEventListener('click', submitQuiz);
    document.getElementById('restart-btn').addEventListener('click', restartQuiz);
    document.getElementById('back-to-start-btn').addEventListener('click', backToStart);
}


function showScreen(screen) {
    loginScreen.classList.remove('active');
    adminScreen.classList.remove('active');
    startScreen.classList.remove('active');
    quizScreen.classList.remove('active');
    resultsScreen.classList.remove('active');
    screen.classList.add('active');
}


function showLoading(show) {
    loading.style.display = show ? 'flex' : 'none';
}


async function handleLogin() {
    const username = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value.trim();
    const errorDiv = document.getElementById('login-error');
    
    if (!username || !password) {
        errorDiv.textContent = 'Please enter both username and password';
        return;
    }
    
    showLoading(true);
    errorDiv.textContent = '';
    
    try {
        const response = await fetch(`${API_BASE_URL}/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });
        
        const result = await response.json();
        
        if (result.success) {
            currentUser = result.user;
            
            if (currentUser.role === 'admin') {
                document.getElementById('admin-username').textContent = currentUser.username;
                showScreen(adminScreen);
                loadAdminQuestions();
            } else {
                document.getElementById('user-username').textContent = currentUser.username;
                showScreen(startScreen);
            }
            
            
            document.getElementById('username').value = '';
            document.getElementById('password').value = '';
        } else {
            errorDiv.textContent = result.message || 'Login failed';
        }
    } catch (error) {
        console.error('Login error:', error);
        errorDiv.textContent = 'Login failed. Please try again.';
    } finally {
        showLoading(false);
    }
}


function logout() {
    currentUser = null;
    showScreen(loginScreen);
    stopTimer();
}

// ===== ADMIN FUNCTIONS =====

async function loadAdminQuestions() {
    showLoading(true);
    
    try {
        const response = await fetch(`${API_BASE_URL}/admin/questions`);
        const questions = await response.json();
        displayAdminQuestions(questions);
    } catch (error) {
        console.error('Error loading questions:', error);
        alert('Failed to load questions');
    } finally {
        showLoading(false);
    }
}

function displayAdminQuestions(questions) {
    const container = document.getElementById('questions-list');
    
    if (questions.length === 0) {
        container.innerHTML = '<p class="no-questions">No questions available. Click "Add New Question" to create one.</p>';
        return;
    }
    
    container.innerHTML = '<h3>All Questions</h3>';
    
    questions.forEach((q, index) => {
        const questionCard = document.createElement('div');
        questionCard.className = 'admin-question-card';
        
        questionCard.innerHTML = `
            <div class="question-header">
                <strong>Question ${index + 1}:</strong> ${q.question_text}
            </div>
            <div class="question-options">
                <div class="option-item ${q.correct_option === 1 ? 'correct-option' : ''}">1. ${q.option1}</div>
                <div class="option-item ${q.correct_option === 2 ? 'correct-option' : ''}">2. ${q.option2}</div>
                <div class="option-item ${q.correct_option === 3 ? 'correct-option' : ''}">3. ${q.option3}</div>
                <div class="option-item ${q.correct_option === 4 ? 'correct-option' : ''}">4. ${q.option4}</div>
            </div>
            <div class="question-actions">
                <button class="btn-small btn-edit" onclick="editQuestion(${q.id})">✏️ Edit</button>
                <button class="btn-small btn-delete" onclick="deleteQuestion(${q.id})">🗑️ Delete</button>
            </div>
        `;
        
        container.appendChild(questionCard);
    });
}

function showAddForm() {
    document.getElementById('form-title').textContent = 'Add New Question';
    document.getElementById('edit-question-id').value = '';
    clearQuestionForm();
    document.getElementById('question-form').style.display = 'block';
    document.getElementById('form-question-text').focus();
}

function clearQuestionForm() {
    document.getElementById('form-question-text').value = '';
    document.getElementById('form-option1').value = '';
    document.getElementById('form-option2').value = '';
    document.getElementById('form-option3').value = '';
    document.getElementById('form-option4').value = '';
    document.getElementById('form-correct-option').value = '1';
}

function hideQuestionForm() {
    document.getElementById('question-form').style.display = 'none';
    clearQuestionForm();
}

async function saveQuestion() {
    const questionId = document.getElementById('edit-question-id').value;
    const questionData = {
        question_text: document.getElementById('form-question-text').value.trim(),
        option1: document.getElementById('form-option1').value.trim(),
        option2: document.getElementById('form-option2').value.trim(),
        option3: document.getElementById('form-option3').value.trim(),
        option4: document.getElementById('form-option4').value.trim(),
        correct_option: parseInt(document.getElementById('form-correct-option').value)
    };
    
    
    if (!questionData.question_text || !questionData.option1 || !questionData.option2 || 
        !questionData.option3 || !questionData.option4) {
        alert('Please fill in all fields');
        return;
    }
    
    showLoading(true);
    
    try {
        let response;
        
        if (questionId) {
            // Update existing question
            response = await fetch(`${API_BASE_URL}/admin/questions/${questionId}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(questionData)
            });
        } else {
            // Create new question
            response = await fetch(`${API_BASE_URL}/admin/questions`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(questionData)
            });
        }
        
        const result = await response.json();
        
        if (result.success) {
            alert(result.message);
            hideQuestionForm();
            loadAdminQuestions();
        } else {
            alert('Failed to save question');
        }
    } catch (error) {
        console.error('Error saving question:', error);
        alert('Failed to save question');
    } finally {
        showLoading(false);
    }
}

window.editQuestion = async function(questionId) {
    showLoading(true);
    
    try {
        const response = await fetch(`${API_BASE_URL}/admin/questions`);
        const questions = await response.json();
        const question = questions.find(q => q.id === questionId);
        
        if (question) {
            document.getElementById('form-title').textContent = 'Edit Question';
            document.getElementById('edit-question-id').value = question.id;
            document.getElementById('form-question-text').value = question.question_text;
            document.getElementById('form-option1').value = question.option1;
            document.getElementById('form-option2').value = question.option2;
            document.getElementById('form-option3').value = question.option3;
            document.getElementById('form-option4').value = question.option4;
            document.getElementById('form-correct-option').value = question.correct_option;
            document.getElementById('question-form').style.display = 'block';
            document.getElementById('form-question-text').focus();
        }
    } catch (error) {
        console.error('Error loading question:', error);
        alert('Failed to load question');
    } finally {
        showLoading(false);
    }
}

window.deleteQuestion = async function(questionId) {
    if (!confirm('Are you sure you want to delete this question?')) {
        return;
    }
    
    showLoading(true);
    
    try {
        const response = await fetch(`${API_BASE_URL}/admin/questions/${questionId}`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        if (result.success) {
            alert(result.message);
            loadAdminQuestions();
        } else {
            alert('Failed to delete question');
        }
    } catch (error) {
        console.error('Error deleting question:', error);
        alert('Failed to delete question');
    } finally {
        showLoading(false);
    }
}

// ===== QUIZ TAKER FUNCTIONS =====

async function fetchQuestions() {
    try {
        const response = await fetch(`${API_BASE_URL}/questions`);
        if (!response.ok) {
            throw new Error('Failed to fetch questions');
        }
        return await response.json();
    } catch (error) {
        console.error('Error fetching questions:', error);
        alert('Failed to load quiz questions. Please try again.');
        return null;
    }
}

async function startQuiz() {
    showLoading(true);
    
    questions = await fetchQuestions();
    
    if (!questions || questions.length === 0) {
        showLoading(false);
        alert('No questions available');
        return;
    }
    
    currentQuestionIndex = 0;
    userAnswers = {};
    elapsedSeconds = 0;
    
    showLoading(false);
    showScreen(quizScreen);
    startTimer();
    displayQuestion();
}

function startTimer() {
    startTime = Date.now();
    timerInterval = setInterval(() => {
        elapsedSeconds = Math.floor((Date.now() - startTime) / 1000);
        updateTimerDisplay();
    }, 1000);
}

function updateTimerDisplay() {
    const minutes = Math.floor(elapsedSeconds / 60);
    const seconds = elapsedSeconds % 60;
    document.getElementById('timer').textContent = `⏱️ ${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
}

function stopTimer() {
    if (timerInterval) {
        clearInterval(timerInterval);
        timerInterval = null;
    }
}

function displayQuestion() {
    const question = questions[currentQuestionIndex];
    
    document.getElementById('question-text').textContent = question.question_text;
    document.getElementById('question-counter').textContent = `Question ${currentQuestionIndex + 1} of ${questions.length}`;
    
    const progress = ((currentQuestionIndex + 1) / questions.length) * 100;
    document.getElementById('progress-fill').style.width = `${progress}%`;
    
    displayOptions(question);
    updateNavigationButtons();
}

function displayOptions(question) {
    const container = document.getElementById('options-container');
    container.innerHTML = '';
    
    const options = [
        { label: 'A', text: question.option1, value: 1 },
        { label: 'B', text: question.option2, value: 2 },
        { label: 'C', text: question.option3, value: 3 },
        { label: 'D', text: question.option4, value: 4 }
    ];
    
    options.forEach(option => {
        const optionDiv = document.createElement('div');
        optionDiv.className = 'option';
        
        const isSelected = userAnswers[question.id] === option.value;
        if (isSelected) {
            optionDiv.classList.add('selected');
        }
        
        optionDiv.innerHTML = `
            <span class="option-label">${option.label}.</span>
            <span class="option-text">${option.text}</span>
        `;
        
        optionDiv.addEventListener('click', () => selectOption(question.id, option.value));
        container.appendChild(optionDiv);
    });
}

function selectOption(questionId, optionValue) {
    userAnswers[questionId] = optionValue;
    displayQuestion();
}

function updateNavigationButtons() {
    document.getElementById('prev-btn').disabled = currentQuestionIndex === 0;
    
    const isLastQuestion = currentQuestionIndex === questions.length - 1;
    
    if (isLastQuestion) {
        document.getElementById('next-btn').style.display = 'none';
        document.getElementById('submit-btn').style.display = 'block';
    } else {
        document.getElementById('next-btn').style.display = 'block';
        document.getElementById('submit-btn').style.display = 'none';
    }
}

function previousQuestion() {
    if (currentQuestionIndex > 0) {
        currentQuestionIndex--;
        displayQuestion();
    }
}

function nextQuestion() {
    if (currentQuestionIndex < questions.length - 1) {
        currentQuestionIndex++;
        displayQuestion();
    }
}

async function submitQuiz() {
    const unansweredCount = questions.length - Object.keys(userAnswers).length;
    
    if (unansweredCount > 0) {
        const confirmSubmit = confirm(`You have ${unansweredCount} unanswered question(s). Do you want to submit anyway?`);
        if (!confirmSubmit) {
            return;
        }
    }
    
    stopTimer();
    showLoading(true);
    
    try {
        const answers = questions.map(q => ({
            question_id: q.id,
            selected_option: userAnswers[q.id] || 0
        }));
        
        const response = await fetch(`${API_BASE_URL}/submit`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ answers })
        });
        
        if (!response.ok) {
            throw new Error('Failed to submit quiz');
        }
        
        const result = await response.json();
        showLoading(false);
        displayResults(result);
        
    } catch (error) {
        console.error('Error submitting quiz:', error);
        showLoading(false);
        alert('Failed to submit quiz. Please try again.');
    }
}

function displayResults(result) {
    showScreen(resultsScreen);
    
    document.getElementById('score-percentage').textContent = `${result.percentage}%`;
    document.getElementById('score-value').textContent = result.score;
    document.getElementById('total-questions').textContent = result.total;
    
    const minutes = Math.floor(elapsedSeconds / 60);
    const seconds = elapsedSeconds % 60;
    document.getElementById('time-taken').textContent = 
        `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
    
    displayDetailedResults(result.details);
}

function displayDetailedResults(details) {
    const container = document.getElementById('detailed-results');
    container.innerHTML = '<h3 style="margin-bottom: 20px; color: #333;">Detailed Results</h3>';
    
    details.forEach((detail, index) => {
        const resultItem = document.createElement('div');
        resultItem.className = `result-item ${detail.is_correct ? 'correct' : 'incorrect'}`;
        
        const statusIcon = detail.is_correct ? '✅' : '❌';
        
        resultItem.innerHTML = `
            <div class="result-question">
                ${statusIcon} Question ${index + 1}: ${detail.question_text}
            </div>
            <div class="result-answer ${detail.is_correct ? 'correct' : 'incorrect'}">
                Your answer: ${detail.user_answer_text}
            </div>
            ${!detail.is_correct ? `
                <div class="result-answer correct">
                    Correct answer: ${detail.correct_answer_text}
                </div>
            ` : ''}
        `;
        
        container.appendChild(resultItem);
    });
}

function restartQuiz() {
    stopTimer();
    currentQuestionIndex = 0;
    userAnswers = {};
    elapsedSeconds = 0;
    startQuiz();
}

function backToStart() {
    stopTimer();
    currentQuestionIndex = 0;
    userAnswers = {};
    questions = [];
    elapsedSeconds = 0;
    showScreen(startScreen);
}


document.addEventListener('DOMContentLoaded', init);
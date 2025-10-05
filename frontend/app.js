// API Configuration
const API_BASE_URL = 'http://localhost:8000/api';

// Global state
let questions = [];
let currentQuestionIndex = 0;
let userAnswers = {};
let timerInterval = null;
let startTime = null;
let elapsedSeconds = 0;

// DOM Elements
const startScreen = document.getElementById('start-screen');
const quizScreen = document.getElementById('quiz-screen');
const resultsScreen = document.getElementById('results-screen');
const loading = document.getElementById('loading');

const startBtn = document.getElementById('start-btn');
const prevBtn = document.getElementById('prev-btn');
const nextBtn = document.getElementById('next-btn');
const submitBtn = document.getElementById('submit-btn');
const restartBtn = document.getElementById('restart-btn');

const questionText = document.getElementById('question-text');
const optionsContainer = document.getElementById('options-container');
const questionCounter = document.getElementById('question-counter');
const progressFill = document.getElementById('progress-fill');
const timerDisplay = document.getElementById('timer');

// Initialize app
function init() {
    startBtn.addEventListener('click', startQuiz);
    prevBtn.addEventListener('click', previousQuestion);
    nextBtn.addEventListener('click', nextQuestion);
    submitBtn.addEventListener('click', submitQuiz);
    restartBtn.addEventListener('click', restart);
}

// Show/hide screens
function showScreen(screen) {
    startScreen.classList.remove('active');
    quizScreen.classList.remove('active');
    resultsScreen.classList.remove('active');
    screen.classList.add('active');
}

// Show/hide loading
function showLoading(show) {
    loading.style.display = show ? 'flex' : 'none';
}

// Fetch questions from API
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

// Start quiz
async function startQuiz() {
    showLoading(true);
    
    questions = await fetchQuestions();
    
    if (!questions || questions.length === 0) {
        showLoading(false);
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

// Start timer
function startTimer() {
    startTime = Date.now();
    timerInterval = setInterval(() => {
        elapsedSeconds = Math.floor((Date.now() - startTime) / 1000);
        updateTimerDisplay();
    }, 1000);
}

// Update timer display
function updateTimerDisplay() {
    const minutes = Math.floor(elapsedSeconds / 60);
    const seconds = elapsedSeconds % 60;
    timerDisplay.textContent = `⏱️ ${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
}

// Stop timer
function stopTimer() {
    if (timerInterval) {
        clearInterval(timerInterval);
        timerInterval = null;
    }
}

// Display current question
function displayQuestion() {
    const question = questions[currentQuestionIndex];
    
    // Update question text
    questionText.textContent = question.question_text;
    
    // Update counter
    questionCounter.textContent = `Question ${currentQuestionIndex + 1} of ${questions.length}`;
    
    // Update progress bar
    const progress = ((currentQuestionIndex + 1) / questions.length) * 100;
    progressFill.style.width = `${progress}%`;
    
    // Display options
    displayOptions(question);
    
    // Update navigation buttons
    updateNavigationButtons();
}

// Display options
function displayOptions(question) {
    optionsContainer.innerHTML = '';
    
    const options = [
        { label: 'A', text: question.option1, value: 1 },
        { label: 'B', text: question.option2, value: 2 },
        { label: 'C', text: question.option3, value: 3 },
        { label: 'D', text: question.option4, value: 4 }
    ];
    
    options.forEach(option => {
        const optionDiv = document.createElement('div');
        optionDiv.className = 'option';
        
        // Check if this option is selected
        const isSelected = userAnswers[question.id] === option.value;
        if (isSelected) {
            optionDiv.classList.add('selected');
        }
        
        optionDiv.innerHTML = `
            <span class="option-label">${option.label}.</span>
            <span class="option-text">${option.text}</span>
        `;
        
        optionDiv.addEventListener('click', () => selectOption(question.id, option.value));
        
        optionsContainer.appendChild(optionDiv);
    });
}

// Select an option
function selectOption(questionId, optionValue) {
    userAnswers[questionId] = optionValue;
    displayQuestion(); // Re-render to show selection
}

// Update navigation buttons
function updateNavigationButtons() {
    // Previous button
    prevBtn.disabled = currentQuestionIndex === 0;
    
    // Next/Submit buttons
    const isLastQuestion = currentQuestionIndex === questions.length - 1;
    
    if (isLastQuestion) {
        nextBtn.style.display = 'none';
        submitBtn.style.display = 'block';
    } else {
        nextBtn.style.display = 'block';
        submitBtn.style.display = 'none';
    }
}

// Navigate to previous question
function previousQuestion() {
    if (currentQuestionIndex > 0) {
        currentQuestionIndex--;
        displayQuestion();
    }
}

// Navigate to next question
function nextQuestion() {
    if (currentQuestionIndex < questions.length - 1) {
        currentQuestionIndex++;
        displayQuestion();
    }
}

// Submit quiz
async function submitQuiz() {
    // Check if all questions are answered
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
        // Format answers for API
        const answers = questions.map(q => ({
            question_id: q.id,
            selected_option: userAnswers[q.id] || 0
        }));
        
        const response = await fetch(`${API_BASE_URL}/submit`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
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

// Display results
function displayResults(result) {
    showScreen(resultsScreen);
    
    // Display score
    document.getElementById('score-percentage').textContent = `${result.percentage}%`;
    document.getElementById('score-value').textContent = result.score;
    document.getElementById('total-questions').textContent = result.total;
    
    // Display time taken
    const minutes = Math.floor(elapsedSeconds / 60);
    const seconds = elapsedSeconds % 60;
    document.getElementById('time-taken').textContent = 
        `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
    
    // Display detailed results
    displayDetailedResults(result.details);
}

// Display detailed results
function displayDetailedResults(details) {
    const detailedResultsContainer = document.getElementById('detailed-results');
    detailedResultsContainer.innerHTML = '<h3 style="margin-bottom: 20px; color: #333;">Detailed Results</h3>';
    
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
        
        detailedResultsContainer.appendChild(resultItem);
    });
}

// Restart quiz
function restart() {
    stopTimer();
    currentQuestionIndex = 0;
    userAnswers = {};
    questions = [];
    elapsedSeconds = 0;
    showScreen(startScreen);
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', init);
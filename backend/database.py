import sqlite3
from typing import List, Dict, Tuple

DB_PATH = "quiz.db"


def get_connection():
    """Create and return a database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize database and populate with sample questions"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create questions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_text TEXT NOT NULL,
            option1 TEXT NOT NULL,
            option2 TEXT NOT NULL,
            option3 TEXT NOT NULL,
            option4 TEXT NOT NULL,
            correct_option INTEGER NOT NULL
        )
    """)
    
    # Check if questions already exist
    cursor.execute("SELECT COUNT(*) FROM questions")
    count = cursor.fetchone()[0]
    
    if count == 0:
        # Insert sample questions
        sample_questions = [
            (
                "What is the capital of France?",
                "London", "Berlin", "Paris", "Madrid",
                3
            ),
            (
                "Which planet is known as the Red Planet?",
                "Venus", "Mars", "Jupiter", "Saturn",
                2
            ),
            (
                "What is 2 + 2?",
                "3", "4", "5", "6",
                2
            ),
            (
                "Who wrote 'Romeo and Juliet'?",
                "Charles Dickens", "William Shakespeare", "Jane Austen", "Mark Twain",
                2
            ),
            (
                "What is the largest ocean on Earth?",
                "Atlantic Ocean", "Indian Ocean", "Arctic Ocean", "Pacific Ocean",
                4
            ),
            (
                "Which programming language is known as the 'language of the web'?",
                "Python", "JavaScript", "Java", "C++",
                2
            ),
            (
                "What is the smallest prime number?",
                "0", "1", "2", "3",
                3
            ),
            (
                "Which year did World War II end?",
                "1943", "1944", "1945", "1946",
                3
            ),
            (
                "What is the chemical symbol for gold?",
                "Go", "Gd", "Au", "Ag",
                3
            ),
            (
                "How many continents are there?",
                "5", "6", "7", "8",
                3
            )
        ]
        
        cursor.executemany("""
            INSERT INTO questions (question_text, option1, option2, option3, option4, correct_option)
            VALUES (?, ?, ?, ?, ?, ?)
        """, sample_questions)
        
        conn.commit()
        print(f"Database initialized with {len(sample_questions)} questions")
    else:
        print(f"Database already contains {count} questions")
    
    conn.close()


def get_questions() -> List[Dict]:
    """
    Fetch all questions without revealing correct answers
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, question_text, option1, option2, option3, option4
        FROM questions
        ORDER BY id
    """)
    
    rows = cursor.fetchall()
    conn.close()
    
    questions = []
    for row in rows:
        questions.append({
            "id": row["id"],
            "question_text": row["question_text"],
            "option1": row["option1"],
            "option2": row["option2"],
            "option3": row["option3"],
            "option4": row["option4"]
        })
    
    return questions


def get_correct_answers() -> Dict[int, int]:
    """
    Fetch correct answers for all questions
    Returns a dictionary mapping question_id to correct_option
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, correct_option FROM questions")
    rows = cursor.fetchall()
    conn.close()
    
    return {row["id"]: row["correct_option"] for row in rows}


def calculate_score(user_answers: Dict[int, int]) -> Tuple[int, int, List[Dict]]:
    """
    Calculate user's score based on their answers
    
    Args:
        user_answers: Dictionary mapping question_id to selected_option
    
    Returns:
        Tuple of (score, total_questions, details_list)
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, question_text, option1, option2, option3, option4, correct_option
        FROM questions
    """)
    
    rows = cursor.fetchall()
    conn.close()
    
    score = 0
    details = []
    
    for row in rows:
        question_id = row["id"]
        correct_option = row["correct_option"]
        user_option = user_answers.get(question_id)
        
        is_correct = user_option == correct_option
        if is_correct:
            score += 1
        
        # Get option texts
        options = [row["option1"], row["option2"], row["option3"], row["option4"]]
        
        detail = {
            "question_id": question_id,
            "question_text": row["question_text"],
            "user_answer": user_option,
            "user_answer_text": options[user_option - 1] if user_option and 1 <= user_option <= 4 else "Not answered",
            "correct_answer": correct_option,
            "correct_answer_text": options[correct_option - 1],
            "is_correct": is_correct
        }
        details.append(detail)
    
    total_questions = len(rows)
    return score, total_questions, details


def clear_db():
    """Clear all questions from database (useful for testing)"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM questions")
    conn.commit()
    conn.close()
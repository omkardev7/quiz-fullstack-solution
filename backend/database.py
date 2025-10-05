import sqlite3
from typing import List, Dict, Tuple, Optional

DB_PATH = "quiz.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('taker', 'admin'))
        )
    """)
    
 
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
    
    
    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]
    
    if user_count == 0:
        default_users = [
            ("admin", "admin123", "admin"),
            ("taker", "taker123", "taker")
        ]
        
        cursor.executemany("""
            INSERT INTO users (username, password, role)
            VALUES (?, ?, ?)
        """, default_users)
        
        conn.commit()
        print(f"✓ Database initialized with {len(default_users)} default users")
        print("  - Admin: admin/admin123")
        print("  - Taker: taker/taker123")
    else:
        print(f"✓ Users already exist ({user_count} users)")
    
    cursor.execute("SELECT COUNT(*) FROM questions")
    count = cursor.fetchone()[0]
    
    if count == 0:
        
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
        
        print(f"Database initialized with {len(sample_questions)} questions")
    
    conn.commit()
    conn.close()


def verify_user(username: str, password: str) -> Optional[Dict]:
    
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, username, role
        FROM users
        WHERE username = ? AND password = ?
    """, (username, password))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            "id": row["id"],
            "username": row["username"],
            "role": row["role"]
        }
    return None


def get_questions() -> List[Dict]:
    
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


def get_questions_with_answers() -> List[Dict]:
   
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT id, question_text, option1, option2, option3, option4, correct_option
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
            "option4": row["option4"],
            "correct_option": row["correct_option"]
        })
    
    return questions


def add_question(question_text: str, option1: str, option2: str, option3: str, 
                option4: str, correct_option: int) -> int:
    
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO questions (question_text, option1, option2, option3, option4, correct_option)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (question_text, option1, option2, option3, option4, correct_option))
    
    question_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return question_id


def update_question(question_id: int, question_text: str, option1: str, option2: str, 
                   option3: str, option4: str, correct_option: int) -> bool:
    
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        UPDATE questions
        SET question_text = ?, option1 = ?, option2 = ?, option3 = ?, option4 = ?, correct_option = ?
        WHERE id = ?
    """, (question_text, option1, option2, option3, option4, correct_option, question_id))
    
    updated = cursor.rowcount > 0
    conn.commit()
    conn.close()
    
    return updated


def delete_question(question_id: int) -> bool:
    
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM questions WHERE id = ?", (question_id,))
    
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    
    return deleted


def calculate_score(user_answers: Dict[int, int]) -> Tuple[int, int, List[Dict]]:
    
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
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM questions")
    cursor.execute("DELETE FROM users")
    conn.commit()
    conn.close()
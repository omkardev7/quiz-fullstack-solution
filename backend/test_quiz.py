import pytest
import sqlite3
import os
from database import init_db, get_questions, calculate_score, get_correct_answers, clear_db, DB_PATH


def setup_test_db():
    """Setup a test database"""
    # Remove existing test database if it exists
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    init_db()


def teardown_test_db():
    """Clean up test database"""
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)


def test_init_db():
    """Test database initialization"""
    setup_test_db()
    
    questions = get_questions()
    assert len(questions) > 0, "Database should contain questions"
    assert all("question_text" in q for q in questions), "All questions should have text"
    
    teardown_test_db()


def test_get_questions_no_correct_answers():
    """Test that get_questions doesn't return correct answers"""
    setup_test_db()
    
    questions = get_questions()
    for question in questions:
        assert "correct_option" not in question, "Questions should not contain correct_option"
        assert "id" in question
        assert "question_text" in question
        assert "option1" in question
        assert "option2" in question
        assert "option3" in question
        assert "option4" in question
    
    teardown_test_db()


def test_calculate_score_all_correct():
    """Test scoring with all correct answers"""
    setup_test_db()
    
    correct_answers = get_correct_answers()
    score, total, details = calculate_score(correct_answers)
    
    assert score == total, "All correct answers should give full score"
    assert all(d["is_correct"] for d in details), "All answers should be marked correct"
    
    teardown_test_db()


def test_calculate_score_all_wrong():
    """Test scoring with all wrong answers"""
    setup_test_db()
    
    correct_answers = get_correct_answers()
    # Create wrong answers (shift by 1, wrapping around)
    wrong_answers = {qid: (ans % 4) + 1 for qid, ans in correct_answers.items()}
    
    score, total, details = calculate_score(wrong_answers)
    
    assert score < total, "Wrong answers should not give full score"
    
    teardown_test_db()


def test_calculate_score_partial():
    """Test scoring with partial correct answers"""
    setup_test_db()
    
    correct_answers = get_correct_answers()
    question_ids = list(correct_answers.keys())
    
    # Answer only half correctly
    partial_answers = {}
    for i, qid in enumerate(question_ids):
        if i < len(question_ids) // 2:
            partial_answers[qid] = correct_answers[qid]
        else:
            partial_answers[qid] = (correct_answers[qid] % 4) + 1
    
    score, total, details = calculate_score(partial_answers)
    
    assert 0 < score < total, "Partial correct answers should give partial score"
    assert score == len(question_ids) // 2, "Score should match number of correct answers"
    
    teardown_test_db()


def test_calculate_score_empty_answers():
    """Test scoring with no answers"""
    setup_test_db()
    
    score, total, details = calculate_score({})
    
    assert score == 0, "No answers should give zero score"
    assert total > 0, "Total questions should still be counted"
    assert all(not d["is_correct"] for d in details), "All should be marked incorrect"
    
    teardown_test_db()


def test_calculate_score_details_format():
    """Test that score details have correct format"""
    setup_test_db()
    
    correct_answers = get_correct_answers()
    score, total, details = calculate_score(correct_answers)
    
    for detail in details:
        assert "question_id" in detail
        assert "question_text" in detail
        assert "user_answer" in detail
        assert "user_answer_text" in detail
        assert "correct_answer" in detail
        assert "correct_answer_text" in detail
        assert "is_correct" in detail
        assert isinstance(detail["is_correct"], bool)
    
    teardown_test_db()


def test_score_percentage_calculation():
    """Test percentage calculation"""
    setup_test_db()
    
    correct_answers = get_correct_answers()
    score, total, details = calculate_score(correct_answers)
    
    percentage = (score / total) * 100
    assert percentage == 100.0, "All correct should give 100%"
    
    teardown_test_db()


def run_all_tests():
    """Run all tests manually"""
    test_functions = [
        test_init_db,
        test_get_questions_no_correct_answers,
        test_calculate_score_all_correct,
        test_calculate_score_all_wrong,
        test_calculate_score_partial,
        test_calculate_score_empty_answers,
        test_calculate_score_details_format,
        test_score_percentage_calculation
    ]
    
    passed = 0
    failed = 0
    
    for test_func in test_functions:
        try:
            test_func()
            print(f"✓ {test_func.__name__} passed")
            passed += 1
        except AssertionError as e:
            print(f"✗ {test_func.__name__} failed: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test_func.__name__} error: {e}")
            failed += 1
    
    print(f"\n{passed} passed, {failed} failed")
    return failed == 0


if __name__ == "__main__":
    # Run tests manually
    success = run_all_tests()
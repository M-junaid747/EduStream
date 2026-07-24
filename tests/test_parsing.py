from app.parsing import (
    extract_answers,
    extract_quiz_keyword,
    is_attendance_message,
    score_answers,
)


def test_is_attendance_message():
    assert is_attendance_message("present")
    assert is_attendance_message("HERE")
    assert not is_attendance_message("QUIZ1 A B C")


def test_extract_quiz_keyword():
    assert extract_quiz_keyword("QUIZ1 A B C") == "QUIZ1"
    assert extract_quiz_keyword("quiz1: A, B, C") == "QUIZ1"
    assert extract_quiz_keyword("") is None


def test_extract_answers_space_separated():
    assert extract_answers("QUIZ1 A B C") == ["A", "B", "C"]


def test_extract_answers_comma_separated():
    assert extract_answers("QUIZ1: A, B, C") == ["A", "B", "C"]


def test_score_answers_full_match():
    assert score_answers(["A", "B", "C"], ["A", "B", "C"]) == 100.0


def test_score_answers_partial_match():
    assert score_answers(["A", "X", "C"], ["A", "B", "C"]) == 66.67


def test_score_answers_no_correct_list():
    assert score_answers(["A"], []) == 0.0

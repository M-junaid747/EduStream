"""
Rule-based parser for incoming WhatsApp/SMS messages.
No AI/LLM involved - pure regex + keyword matching, so it works for free
and is fully deterministic/auditable.

Supported message formats (case-insensitive):
  "PRESENT"                      -> attendance mark
  "HERE"                         -> attendance mark
  "QUIZ1 A B C"                  -> quiz answers for keyword QUIZ1
  "QUIZ1: A, B, C"               -> quiz answers (punctuation tolerant)
"""
import re
from typing import Optional

ATTENDANCE_KEYWORDS = {"present", "here", "attend", "attendance"}


def is_attendance_message(text: str) -> bool:
    cleaned = text.strip().lower()
    return cleaned in ATTENDANCE_KEYWORDS


def extract_quiz_keyword(text: str) -> Optional[str]:
    """Pulls the leading token, e.g. 'QUIZ1' from 'QUIZ1 A B C' or 'QUIZ1: A,B,C'."""
    match = re.match(r"^\s*([A-Za-z0-9_]+)", text)
    if not match:
        return None
    return match.group(1).upper()


def extract_answers(text: str) -> list[str]:
    """
    Extracts answer tokens after the keyword.
    'QUIZ1 A B C'   -> ['A', 'B', 'C']
    'QUIZ1: A, B, C'-> ['A', 'B', 'C']
    'QUIZ1 1 2 3'   -> ['1', '2', '3']
    """
    # Strip the leading keyword token
    remainder = re.sub(r"^\s*[A-Za-z0-9_]+[:\s]*", "", text, count=1)
    # Split on commas/whitespace, drop empty tokens
    tokens = [t.strip().upper() for t in re.split(r"[,\s]+", remainder) if t.strip()]
    return tokens


def score_answers(student_answers: list[str], correct_answers: list[str]) -> float:
    """Returns percentage score 0-100. Compares position by position."""
    if not correct_answers:
        return 0.0
    total = len(correct_answers)
    correct = 0
    for i, ans in enumerate(correct_answers):
        if i < len(student_answers) and student_answers[i] == ans.strip().upper():
            correct += 1
    return round((correct / total) * 100, 2)

from fastapi import APIRouter, Depends, Form
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Quiz, Response, Student
from app.parsing import (
    extract_answers,
    extract_quiz_keyword,
    is_attendance_message,
    score_answers,
)

router = APIRouter(prefix="/webhook", tags=["webhook"])


def _normalize_phone(raw: str) -> str:
    # Twilio sends "whatsapp:+1234567890" or "+1234567890"
    return raw.replace("whatsapp:", "").strip()


@router.post("/twilio", response_class=PlainTextResponse)
def receive_message(
    From: str = Form(...),
    Body: str = Form(...),
    db: Session = Depends(get_db),
):
    """
    Twilio calls this endpoint (application/x-www-form-urlencoded) for every
    inbound WhatsApp/SMS message. Configure this URL in the Twilio console
    as the 'A message comes in' webhook.
    """
    phone = _normalize_phone(From)
    text = Body.strip()

    student = db.query(Student).filter(Student.phone_number == phone).first()
    if not student:
        # Unknown number - store nothing, reply with guidance.
        return "Sorry, this number isn't registered with a class yet. Ask your teacher to add you."

    if is_attendance_message(text):
        response = Response(
            student_id=student.id,
            quiz_id=None,
            raw_message=text,
            parsed_answers=None,
            score=None,
            is_attendance=True,
        )
        db.add(response)
        db.commit()
        return f"Attendance recorded for {student.name}. Thanks!"

    keyword = extract_quiz_keyword(text)
    quiz = (
        db.query(Quiz)
        .filter(
            Quiz.keyword == keyword,
            Quiz.class_group_id == student.class_group_id,
            Quiz.is_active.is_(True),
        )
        .first()
        if keyword
        else None
    )

    if not quiz:
        return "Reply PRESENT for attendance, or e.g. 'QUIZ1 A B C' to answer a quiz."

    student_answers = extract_answers(text)
    correct_answers = [a.strip() for a in quiz.correct_answers.split(",")]
    pct = score_answers(student_answers, correct_answers)

    response = Response(
        student_id=student.id,
        quiz_id=quiz.id,
        raw_message=text,
        parsed_answers=",".join(student_answers),
        score=pct,
        is_attendance=False,
    )
    db.add(response)
    db.commit()

    return f"Got it, {student.name}! You scored {pct}% on {quiz.title}."

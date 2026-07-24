from collections import defaultdict

from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.auth import get_current_teacher
from app.database import get_db
from app.models import ClassGroup, Quiz, Response, Student, Teacher

router = APIRouter(tags=["dashboard"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@router.get("/dashboard")
def dashboard_page(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})


@router.get("/api/analytics/{class_group_id}")
def class_analytics(
    class_group_id: int,
    db: Session = Depends(get_db),
    teacher: Teacher = Depends(get_current_teacher),
):
    class_group = (
        db.query(ClassGroup)
        .filter(ClassGroup.id == class_group_id, ClassGroup.teacher_id == teacher.id)
        .first()
    )
    if not class_group:
        return {"error": "Class not found"}

    students = db.query(Student).filter(Student.class_group_id == class_group_id).all()
    student_ids = [s.id for s in students]
    responses = db.query(Response).filter(Response.student_id.in_(student_ids)).all()

    total_students = len(students)
    attendance_count = defaultdict(int)
    score_by_student = defaultdict(list)
    wrong_answer_topics = defaultdict(int)

    for r in responses:
        if r.is_attendance:
            attendance_count[r.student_id] += 1
        elif r.score is not None:
            score_by_student[r.student_id].append(r.score)
            if r.score < 50 and r.quiz:
                wrong_answer_topics[r.quiz.topic] += 1

    attendance_pct = (
        round(sum(1 for sid in attendance_count if attendance_count[sid] > 0) / total_students * 100, 1)
        if total_students
        else 0
    )

    score_trend = []
    for r in sorted(responses, key=lambda x: x.received_at):
        if r.score is not None:
            score_trend.append({"date": r.received_at.isoformat(), "score": r.score})

    at_risk = []
    for s in students:
        scores = score_by_student.get(s.id, [])
        avg = sum(scores) / len(scores) if scores else None
        attended = attendance_count.get(s.id, 0)
        if (avg is not None and avg < 50) or (avg is None and attended == 0):
            at_risk.append({"name": s.name, "avg_score": avg, "attendance_count": attended})

    return {
        "class_name": class_group.name,
        "total_students": total_students,
        "attendance_pct": attendance_pct,
        "score_trend": score_trend,
        "common_weak_topics": sorted(
            wrong_answer_topics.items(), key=lambda x: x[1], reverse=True
        )[:5],
        "at_risk_students": at_risk,
    }

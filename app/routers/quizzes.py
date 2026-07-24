from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_teacher
from app.database import get_db
from app.models import ClassGroup, Quiz, Student, Teacher
from app.schemas import (
    ClassGroupCreate,
    ClassGroupOut,
    QuizCreate,
    QuizOut,
    StudentCreate,
    StudentOut,
)

router = APIRouter(tags=["management"])


@router.post("/classes", response_model=ClassGroupOut)
def create_class(
    payload: ClassGroupCreate,
    db: Session = Depends(get_db),
    teacher: Teacher = Depends(get_current_teacher),
):
    class_group = ClassGroup(name=payload.name, teacher_id=teacher.id)
    db.add(class_group)
    db.commit()
    db.refresh(class_group)
    return class_group


@router.get("/classes", response_model=list[ClassGroupOut])
def list_classes(
    db: Session = Depends(get_db),
    teacher: Teacher = Depends(get_current_teacher),
):
    return db.query(ClassGroup).filter(ClassGroup.teacher_id == teacher.id).all()


@router.post("/students", response_model=StudentOut)
def create_student(
    payload: StudentCreate,
    db: Session = Depends(get_db),
    teacher: Teacher = Depends(get_current_teacher),
):
    class_group = (
        db.query(ClassGroup)
        .filter(ClassGroup.id == payload.class_group_id, ClassGroup.teacher_id == teacher.id)
        .first()
    )
    if not class_group:
        raise HTTPException(status_code=404, detail="Class not found")

    existing = db.query(Student).filter(Student.phone_number == payload.phone_number).first()
    if existing:
        raise HTTPException(status_code=400, detail="Phone number already registered")

    student = Student(
        name=payload.name,
        phone_number=payload.phone_number,
        class_group_id=payload.class_group_id,
    )
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


@router.get("/students", response_model=list[StudentOut])
def list_students(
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
        raise HTTPException(status_code=404, detail="Class not found")
    return db.query(Student).filter(Student.class_group_id == class_group_id).all()


@router.post("/quizzes", response_model=QuizOut)
def create_quiz(
    payload: QuizCreate,
    db: Session = Depends(get_db),
    teacher: Teacher = Depends(get_current_teacher),
):
    class_group = (
        db.query(ClassGroup)
        .filter(ClassGroup.id == payload.class_group_id, ClassGroup.teacher_id == teacher.id)
        .first()
    )
    if not class_group:
        raise HTTPException(status_code=404, detail="Class not found")

    quiz = Quiz(
        title=payload.title,
        class_group_id=payload.class_group_id,
        keyword=payload.keyword.upper(),
        correct_answers=payload.correct_answers,
        topic=payload.topic,
    )
    db.add(quiz)
    db.commit()
    db.refresh(quiz)
    return quiz


@router.get("/quizzes", response_model=list[QuizOut])
def list_quizzes(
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
        raise HTTPException(status_code=404, detail="Class not found")
    return db.query(Quiz).filter(Quiz.class_group_id == class_group_id).all()

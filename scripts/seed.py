"""
Populates the database with a demo teacher, class, students, and one quiz
so you can try the dashboard immediately.

Run with:  python scripts/seed.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.auth import hash_password
from app.database import Base, SessionLocal, engine
from app.models import ClassGroup, Quiz, Student, Teacher

Base.metadata.create_all(bind=engine)
db = SessionLocal()

if not db.query(Teacher).filter(Teacher.email == "demo@teacher.com").first():
    teacher = Teacher(
        name="Demo Teacher",
        email="demo@teacher.com",
        hashed_password=hash_password("demo1234"),
    )
    db.add(teacher)
    db.commit()
    db.refresh(teacher)

    class_group = ClassGroup(name="Grade 5 - Math", teacher_id=teacher.id)
    db.add(class_group)
    db.commit()
    db.refresh(class_group)

    students = [
        Student(name="Amina", phone_number="+10000000001", class_group_id=class_group.id),
        Student(name="Bilal", phone_number="+10000000002", class_group_id=class_group.id),
        Student(name="Chen", phone_number="+10000000003", class_group_id=class_group.id),
    ]
    db.add_all(students)

    quiz = Quiz(
        title="Fractions Quiz 1",
        class_group_id=class_group.id,
        keyword="QUIZ1",
        correct_answers="A,B,C",
        topic="fractions",
    )
    db.add(quiz)
    db.commit()

    print("Seeded demo teacher: demo@teacher.com / demo1234")
    print(f"Class ID: {class_group.id}")
else:
    print("Demo data already exists.")

db.close()

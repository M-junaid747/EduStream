import datetime as dt

from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, ForeignKey, Float, Text
)
from sqlalchemy.orm import relationship

from app.database import Base


class Teacher(Base):
    __tablename__ = "teachers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=dt.datetime.utcnow)

    classes = relationship("ClassGroup", back_populates="teacher")


class ClassGroup(Base):
    __tablename__ = "class_groups"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=False)

    teacher = relationship("Teacher", back_populates="classes")
    students = relationship("Student", back_populates="class_group")
    quizzes = relationship("Quiz", back_populates="class_group")


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    phone_number = Column(String(32), unique=True, index=True, nullable=False)
    class_group_id = Column(Integer, ForeignKey("class_groups.id"), nullable=False)

    class_group = relationship("ClassGroup", back_populates="students")
    responses = relationship("Response", back_populates="student")


class Quiz(Base):
    __tablename__ = "quizzes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    class_group_id = Column(Integer, ForeignKey("class_groups.id"), nullable=False)
    keyword = Column(String(32), nullable=False)  # e.g. "QUIZ1" - students reply "QUIZ1 A B C"
    correct_answers = Column(String(255), nullable=False)  # e.g. "A,B,C"
    topic = Column(String(120), default="general")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=dt.datetime.utcnow)

    class_group = relationship("ClassGroup", back_populates="quizzes")
    responses = relationship("Response", back_populates="quiz")


class Response(Base):
    __tablename__ = "responses"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    quiz_id = Column(Integer, ForeignKey("quizzes.id"), nullable=True)
    raw_message = Column(Text, nullable=False)
    parsed_answers = Column(String(255), nullable=True)
    score = Column(Float, nullable=True)  # percentage 0-100
    is_attendance = Column(Boolean, default=False)
    received_at = Column(DateTime, default=dt.datetime.utcnow)

    student = relationship("Student", back_populates="responses")
    quiz = relationship("Quiz", back_populates="responses")

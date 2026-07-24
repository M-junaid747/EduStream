import datetime as dt
from typing import Optional

from pydantic import BaseModel, EmailStr


class TeacherCreate(BaseModel):
    name: str
    email: EmailStr
    password: str


class TeacherOut(BaseModel):
    id: int
    name: str
    email: EmailStr

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ClassGroupCreate(BaseModel):
    name: str


class ClassGroupOut(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class StudentCreate(BaseModel):
    name: str
    phone_number: str
    class_group_id: int


class StudentOut(BaseModel):
    id: int
    name: str
    phone_number: str

    class Config:
        from_attributes = True


class QuizCreate(BaseModel):
    title: str
    class_group_id: int
    keyword: str
    correct_answers: str  # comma separated, e.g. "A,B,C"
    topic: str = "general"


class QuizOut(BaseModel):
    id: int
    title: str
    keyword: str
    topic: str
    is_active: bool

    class Config:
        from_attributes = True


class ResponseOut(BaseModel):
    id: int
    student_id: int
    quiz_id: Optional[int]
    raw_message: str
    score: Optional[float]
    is_attendance: bool
    received_at: dt.datetime

    class Config:
        from_attributes = True

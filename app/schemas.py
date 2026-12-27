
from pydantic import BaseModel, EmailStr, Field 
from datetime import date
from typing import Optional


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8)

class LoginRequest(BaseModel):
    username_or_email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


class UserResponse(BaseModel):
    user_id: int
    username: str
    email: EmailStr
    role: str        


class StudentCreate(BaseModel):

    student_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    contact_number: Optional[str] = None
    email_id: Optional[str] = None
    address: Optional[str] = None

    father_name: Optional[str] = None
    father_contact_number: Optional[str] = None
    mother_name:Optional [str] = None
    mother_contact_number: Optional[str] = None
    guardian_name: Optional[str] = None

    admission_number:Optional [str] = None
    class_and_standard: Optional[str] = None
    section: Optional[str] = None
    previous_school_name:Optional [str] = None
    previous_class: Optional[str] = None
    academic_year: Optional[str] = None
    admission_date :Optional[str] = None


class StudentResponse(BaseModel):

    student_id: int

    student_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None

    contact_number: Optional[str] = None
    email_id: Optional[str] = None
    address: Optional[str] = None

    father_name: Optional[str] = None
    father_contact_number: Optional[str] = None

    mother_name: Optional[str] = None
    mother_contact_number: Optional[str] = None

    guardian_name: Optional[str] = None

    admission_number: Optional[str] = None
    class_and_standard: Optional[str] = None
    section: Optional[str] = None

    previous_school_name: Optional[str] = None
    previous_class: Optional[str] = None

    academic_year: Optional[str] = None
    admission_date: Optional[date] = None

    class Config:
        from_attributes = True
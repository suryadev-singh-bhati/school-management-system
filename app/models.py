

from sqlalchemy import (String, Integer, Column, Date, Text, ForeignKey)
from app.database import Base
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    name = Column(String(75), nullable=True)
    email = Column(String(255), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    

class Student(Base):
    __tablename__ = "students"
    student_id = Column(Integer,primary_key=True,index=True,autoincrement=True)

    student_name = Column(String(150),nullable=True)
    date_of_birth = Column(Date, nullable=True)
    gender = Column(String(25),nullable=True)
    contact_number = Column(String(25),unique=True,nullable=True)
    email_id = Column(String(200),unique=True,nullable=True)
    address = Column(Text,nullable=True)

    father_name = Column(String(150),nullable=False)
    father_contact_number = Column(String(25),unique=True,nullable=True)
    mother_name = Column(String(150),nullable=True)
    mother_contact_number = Column(String(25),nullable=True)
    guardian_name = Column(String(150),nullable=True)

    admission_number = Column(String(50),unique=True,nullable=True)
    class_and_standard = Column(String(50),nullable=True)
    section = Column(String(50),nullable=True)
    previous_school_name = Column(String(250),nullable=True)
    previous_class = Column(String(50),nullable=True)
    academic_year = Column(String(50),nullable=True)
    admission_date = Column(Date,nullable=True)   




class Attendance(Base):
    __tablename__ = "attendance"

    attendance_id = Column(Integer,primary_key=True,index=True,autoincrement=True)
    student_id = Column(Integer,ForeignKey("students.student_id"),nullable=False)
    attendance_date = Column(Date, nullable=False)
    academic_year = Column(String(50), nullable=False)
    class_name = Column(String(50), nullable=False)
    section = Column(String(50), nullable=False)
    status = Column(String(20), nullable=False, default="Present")
    student = relationship("Student", foreign_keys=[student_id])


class Teacher(Base):
    __tablename__ = "teachers"

    teacher_id = Column(Integer, primary_key=True, index=True)

    teacher_name = Column(String(100), nullable=False)
    date_of_birth = Column(Date, nullable=False)
    gender = Column(String(10), nullable=False)
    contact_number = Column(String(15), unique=True, nullable=False)
    email_id = Column(String(100), unique=True, nullable=False)
    address = Column(String(255), nullable=False)
    qualification = Column(String(100), nullable=False)
    subject = Column(String(100), nullable=False)
    experience = Column(Integer, nullable=False)
    joining_date = Column(Date, nullable=False)
    salary = Column(Integer, nullable=False)



class Class(Base):
    __tablename__ = "classes"

    class_id = Column(Integer, primary_key=True, index=True)
    class_name = Column(String(50), nullable=False)
    section = Column(String(10), nullable=False)
    academic_year = Column(String(20), nullable=False)
    class_teacher = Column(String(100), nullable=False)
    room_number = Column(String(20), nullable=False)

   
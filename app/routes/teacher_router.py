
from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import date

from app.database import get_db
from app.models import Teacher


router = APIRouter()

templates = Jinja2Templates(directory="app/templates")





@router.get("/list", response_class=HTMLResponse)
def teacher_list(request: Request, db: Session = Depends(get_db)):
    teachers = db.query(Teacher).all()

    return templates.TemplateResponse(
        request=request,
        name="teacher/teacher_list.html",
        context={"teachers": teachers}
    )

@router.get("/")
def teacher_home():
    return RedirectResponse(url="/teachers/list")

@router.get("/add", response_class=HTMLResponse)
def add_teacher_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="teacher/add_teacher.html",
        context={}
    )


@router.post("/add")
def add_teacher(
    teacher_name: str = Form(...),
    date_of_birth: date = Form(...),
    gender: str = Form(...),
    contact_number: str = Form(...),
    email_id: str = Form(...),
    address: str = Form(...),
    qualification: str = Form(...),
    subject: str = Form(...),
    experience: int = Form(...),
    joining_date: date = Form(...),
    salary: int = Form(...),
    db: Session = Depends(get_db)
):
    new_teacher = Teacher(
        teacher_name=teacher_name,
        date_of_birth=date_of_birth,
        gender=gender,
        contact_number=contact_number,
        email_id=email_id,
        address=address,
        qualification=qualification,
        subject=subject,
        experience=experience,
        joining_date=joining_date,
        salary=salary
    )

    db.add(new_teacher)
    db.commit()
    db.refresh(new_teacher)

    return RedirectResponse(
        url="/teachers/list",
        status_code=303
    )


@router.get("/edit/{teacher_id}", response_class=HTMLResponse)
def edit_teacher_page(
    teacher_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    teacher = db.query(Teacher).filter(
        Teacher.teacher_id == teacher_id
    ).first()

    return templates.TemplateResponse(
        request=request,
        name="teacher/edit_teacher.html",
        context={"teacher": teacher}
    )


@router.post("/edit/{teacher_id}")
def update_teacher(
    teacher_id: int,
    teacher_name: str = Form(...),
    date_of_birth: date = Form(...),
    gender: str = Form(...),
    contact_number: str = Form(...),
    email_id: str = Form(...),
    address: str = Form(...),
    qualification: str = Form(...),
    subject: str = Form(...),
    experience: int = Form(...),
    joining_date: date = Form(...),
    salary: int = Form(...),
    db: Session = Depends(get_db)
):
    teacher = db.query(Teacher).filter(
        Teacher.teacher_id == teacher_id
    ).first()

    if teacher:
        teacher.teacher_name = teacher_name
        teacher.date_of_birth = date_of_birth
        teacher.gender = gender
        teacher.contact_number = contact_number
        teacher.email_id = email_id
        teacher.address = address
        teacher.qualification = qualification
        teacher.subject = subject
        teacher.experience = experience
        teacher.joining_date = joining_date
        teacher.salary = salary

        db.commit()

    return RedirectResponse(
        url="/teachers/list",
        status_code=303
    )



@router.post("/delete/{teacher_id}")
def delete_teacher(
    teacher_id: int,
    db: Session = Depends(get_db)
):
    teacher = db.query(Teacher).filter(
        Teacher.teacher_id == teacher_id
    ).first()

    if teacher:
        db.delete(teacher)
        db.commit()

    return RedirectResponse(
        url="/teachers/list",
        status_code=303
    )



@router.get("/search", response_class=HTMLResponse)
def search_teacher(
    request: Request,
    teacher_name: str = "",
    db: Session = Depends(get_db)
):
    teachers = db.query(Teacher).filter(
        Teacher.teacher_name == teacher_name
    ).all()

    return templates.TemplateResponse(
        request=request,
        name="teacher/teacher_list.html",
        context={"teachers": teachers}
    )


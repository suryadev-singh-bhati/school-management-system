
from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import date

from app.database import get_db
from app.models import Student, Attendance


router = APIRouter()

templates = Jinja2Templates(directory="app/templates")



@router.get("/")
def attendance_home():
    return RedirectResponse(url="/attendance/list")

@router.get("/mark", response_class=HTMLResponse)
def mark_attendance_page(
    request: Request,
    academic_year: str = "",
    class_name: str = "",
    section: str = "",
    attendance_date: date = Depends(date.today),
    db: Session = Depends(get_db)
):

    students = []

    if academic_year and class_name and section:

        students = db.query(Student).filter(
            Student.academic_year == academic_year,
            Student.class_and_standard == class_name,
            Student.section == section
        ).all()

    return templates.TemplateResponse(
        request=request,
        name="attendance/mark_attendance.html",
        context={
            "students": students,
            "academic_year": academic_year,
            "class_name": class_name,
            "section": section,
            "attendance_date": attendance_date,
            "today": date.today()
        }
    )



@router.post("/save")
def save_attendance(
    academic_year: str = Form(...),
    class_name: str = Form(...),
    section: str = Form(...),
    attendance_date: date = Form(...),
    student_ids: list[int] = Form(...),
    statuses: list[str] = Form(...),
    db: Session = Depends(get_db)
):

    if attendance_date > date.today():
        return HTMLResponse(
            "Future date is not allowed",
            status_code=400
        )

    if len(student_ids) != len(statuses):
        return HTMLResponse(
            "Student and status count does not match",
            status_code=400
        )

    for i in range(len(student_ids)):

        student_id = student_ids[i]
        status = statuses[i]

        student = db.query(Student).filter(
            Student.student_id == student_id,
            Student.academic_year == academic_year,
            Student.class_and_standard == class_name,
            Student.section == section
        ).first()

        if student:

            attendance = Attendance(
                student_id=student_id,
                attendance_date=attendance_date,
                academic_year=academic_year,
                class_name=class_name,
                section=section,
                status=status
            )

            db.add(attendance)

    db.commit()

    return RedirectResponse(
        url="/attendance/mark",
        status_code=303
    )




@router.get("/list", response_class=HTMLResponse)
def attendance_list(
    request: Request,
    db: Session = Depends(get_db)
):

    attendance_list = db.query(Attendance).all()

    return templates.TemplateResponse(
        request=request,
        name="attendance/attendance_list.html",
        context={
            "attendance_list": attendance_list
        }
    )
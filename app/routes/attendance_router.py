
from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import date
from fastapi import HTTPException
from app.database import get_db
from app.models import Student, Attendance
from app.routes.auth import get_current_user


router = APIRouter(dependencies=[Depends(get_current_user)])

templates = Jinja2Templates(directory="app/templates")


def get_academic_year_options(db: Session, selected_year: str = ""):
    year = date.today().year

    options = set()
    for y in range(year - 2, year + 3):
        options.add(f"{y}-{y + 1}")

    for y, in db.query(Student.academic_year).distinct().all():
        if y:
            options.add(y)
    for y, in db.query(Attendance.academic_year).distinct().all():
        if y:
            options.add(y)
    if selected_year:
        options.add(selected_year)
    return sorted(options)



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

    academic_year_options = get_academic_year_options(db, academic_year)

    return templates.TemplateResponse(
        request=request,
        name="attendance/mark_attendance.html",
        context={
            "students": students,
            "academic_year": academic_year,
            "academic_year_options": academic_year_options,
            "class_name": class_name,
            "section": section,
            "attendance_date": attendance_date,
            "today": date.today()
        }
    )



@router.post("/save")
def save_attendance(
    request: Request,
    academic_year: str = Form(...),
    class_name: str = Form(...),
    section: str = Form(...),
    attendance_date: date = Form(...),
    student_id: list[int] = Form(...),
    status: list[str] = Form(...),
    db: Session = Depends(get_db)
):

    if len(student_id) != len(status):
        return HTMLResponse(
            content="Student ID and status count do not match",
            status_code=400
        )

    for i in range(len(student_id)):

        current_student_id = student_id[i]
        current_status = status[i]

        allready_attendance = db.query(Attendance).filter(
            Attendance.student_id == current_student_id,
            Attendance.attendance_date == attendance_date
        ).first()

        if allready_attendance:
            return templates.TemplateResponse(
                request=request,
                name="attendance/mark_attendance.html",
                context={
                    "error": "Attendance already marked for this student today!"
                },
                status_code=400
            )

        student = db.query(Student).filter(
            Student.student_id == current_student_id,
            Student.academic_year == academic_year,
            Student.class_and_standard == class_name,
            Student.section == section
        ).first()

        if student:

            attendance = Attendance(
                student_id=current_student_id,
                attendance_date=attendance_date,
                academic_year=academic_year,
                class_name=class_name,
                section=section,
                status=current_status
            )

            db.add(attendance)

    db.commit()

    return RedirectResponse(
        url="/attendance/list",
        status_code=303
    )


@router.get("/")
def attendance_home():
    return RedirectResponse(url="/attendance/list")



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



@router.get("/edit/{attendance_id}", response_class=HTMLResponse)
def edit_attendance_page(
    request: Request,
    attendance_id: int,
    db: Session = Depends(get_db)
):

    attendance = db.query(Attendance).filter(
        Attendance.attendance_id == attendance_id
    ).first()

    if attendance is None:
        raise HTTPException(
            status_code=404,
            detail="Attendance not found"
        )

    academic_year_options = get_academic_year_options(db, attendance.academic_year or "")

    return templates.TemplateResponse(
        request=request,
        name="attendance/edit_attendance.html",
        context={
            "attendance": attendance,
            "academic_year_options": academic_year_options
        }
    )



@router.post("/edit/{attendance_id}")
def update_attendance(
    attendance_id: int,
    academic_year: str = Form(...),
    class_name: str = Form(...),
    section: str = Form(...),
    attendance_date: date = Form(...),
    status: str = Form(...),
    db: Session = Depends(get_db)
):

    attendance = db.query(Attendance).filter(
        Attendance.attendance_id == attendance_id
    ).first()

    if attendance is None:
        raise HTTPException(
            status_code=404,
            detail="Attendance not found"
        )

    if attendance_date > date.today():
        return HTMLResponse(
            content="Future date is not allowed",
            status_code=400
        )

    attendance.academic_year = academic_year
    attendance.class_name = class_name
    attendance.section = section
    attendance.attendance_date = attendance_date
    attendance.status = status

    db.commit()

    db.refresh(attendance)

    return RedirectResponse(
        url="/attendance/list",
        status_code=303
    )



@router.post("/delete/{attendance_id}")
def delete_attendance(
    attendance_id: int,
    db: Session = Depends(get_db)
):

    attendance = db.query(Attendance).filter(
        Attendance.attendance_id == attendance_id
    ).first()

    if attendance is None:
        return RedirectResponse(
            url="/attendance/list",
            status_code=303
        )

    db.delete(attendance)
    db.commit()

    return RedirectResponse(
        url="/attendance/list",
        status_code=303
    )
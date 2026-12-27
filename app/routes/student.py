
from fastapi import APIRouter , Request, Form , Depends
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from datetime import date

from fastapi import HTTPException
from app.database import get_db
from app.models import Student


router = APIRouter()

templates = Jinja2Templates(directory="app/templates")

@router.get("/add", response_class=HTMLResponse)
def add_student_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="student/add_student.html",
        context={
            "message": ""
        }
    )

@router.post("/add", response_class=HTMLResponse)
async def add_student(
    request: Request,

    student_name: str = Form(...),
    date_of_birth: date = Form(...),
    gender: str = Form(...),
    contact_number: str = Form(...),
    email_id: str = Form(""),
    address: str = Form(...),

    father_name: str = Form(...),
    father_contact_number: str = Form(...),
    mother_name: str = Form(...),
    mother_contact_number: str = Form(...),
    guardian_name: str = Form(""),

    admission_number: str = Form(...),
    class_and_standard: str = Form(...),
    section: str = Form(...),
    previous_school_name: str = Form(""),
    previous_class: str = Form(""),
    academic_year: str = Form(...),
    admission_date: date = Form(...),

    db: Session = Depends(get_db)
):

    try:

        new_student = Student(

            student_name=student_name,
            date_of_birth=date_of_birth,
            gender=gender,
            contact_number=contact_number,
            email_id=email_id,
            address=address,

            father_name=father_name,
            father_contact_number=father_contact_number,
            mother_name=mother_name,
            mother_contact_number=mother_contact_number,
            guardian_name=guardian_name,

            admission_number=admission_number,
            class_and_standard=class_and_standard,
            section=section,
            previous_school_name=previous_school_name,
            previous_class=previous_class,
            academic_year=academic_year,
            admission_date=admission_date
        )

        db.add(new_student)

        db.commit()

        db.refresh(new_student)

        return RedirectResponse(
            url="/students/list",
            status_code=303
        )

    except Exception as e:

        db.rollback()

        return templates.TemplateResponse(
            request=request,
            name="student/add_student.html",
            context={
                "message": f"Error saving student: {str(e)}"
            },
            status_code=500
        )



@router.get("/list",response_class=HTMLResponse)
def student_list(request: Request,db:Session = Depends(get_db)):

    students = db.query(Student).all()

    return templates.TemplateResponse(
        request=request,
        name="student/student_list.html",
        context={"students":students}
    )    




from fastapi import HTTPException


@router.get("/edit/{student_id}", response_class=HTMLResponse)
def edit_student_page(
    request: Request,
    student_id: int,
    db: Session = Depends(get_db)
):
    student = db.query(Student).filter(
        Student.student_id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return templates.TemplateResponse(
        request=request,
        name="student/edit_student.html",
        context={
            "student": student
        }
    )


@router.post("/edit/{student_id}")
def update_student(
    request: Request,
    student_id: int,

    student_name: str = Form(...),
    date_of_birth: date = Form(...),
    gender: str = Form(...),
    contact_number: str = Form(...),
    email_id: str = Form(""),
    address: str = Form(...),

    father_name: str = Form(...),
    father_contact_number: str = Form(...),
    mother_name: str = Form(...),
    mother_contact_number: str = Form(...),
    guardian_name: str = Form(""),

    admission_number: str = Form(...),
    class_and_standard: str = Form(...),
    section: str = Form(...),
    previous_school_name: str = Form(""),
    previous_class: str = Form(""),
    academic_year: str = Form(...),
    admission_date: date = Form(...),

    db: Session = Depends(get_db)
):

    student = db.query(Student).filter(
        Student.student_id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    try:

        student.student_name = student_name
        student.date_of_birth = date_of_birth
        student.gender = gender
        student.contact_number = contact_number
        student.email_id = email_id
        student.address = address

        student.father_name = father_name
        student.father_contact_number = father_contact_number
        student.mother_name = mother_name
        student.mother_contact_number = mother_contact_number
        student.guardian_name = guardian_name

        student.admission_number = admission_number
        student.class_and_standard = class_and_standard
        student.section = section
        student.previous_school_name = previous_school_name
        student.previous_class = previous_class
        student.academic_year = academic_year
        student.admission_date = admission_date

        db.commit()

        db.refresh(student)

        return RedirectResponse(
            url="/students/list",
            status_code=303
        )

    except Exception as e:

        db.rollback()

        return templates.TemplateResponse(
            request=request,
            name="student/edit_student.html",
            context={"message": str(e)},
            status_code=500
        )


@router.get("/list")
def student_list(
    request: Request,
    search: str = "",
    db: Session = Depends(get_db)
):
    query = db.query(Student)

    if search:
        query = query.filter(
            (Student.student_name == search) |
            (Student.contact_number == search) |
            (Student.email_id == search) |
            (Student.admission_number == search)
        )

        if search.isdigit():
            query = query.filter(
                (Student.student_id == int(search)) |
                (Student.student_name == search) |
                (Student.contact_number == search) |
                (Student.email_id == search) |
                (Student.admission_number == search)
            )

    students = query.all()

    return templates.TemplateResponse(
        request=request,
        name="student/student_list.html",
        context={
            "students": students,
            "search": search
        }
    )


from fastapi import HTTPException
from fastapi.responses import RedirectResponse


@router.post("/delete/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    student = db.query(Student).filter(
        Student.student_id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    db.delete(student)
    db.commit()

    return RedirectResponse(
        url="/students/list",
        status_code=303
    )
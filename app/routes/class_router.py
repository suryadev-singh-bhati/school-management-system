

from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Class, Student , Teacher


router = APIRouter()

templates = Jinja2Templates(directory="app/templates")

@router.get("/")
def class_home():
    return RedirectResponse(url="/classes/list")

@router.get("/list", response_class=HTMLResponse)
def class_list(request: Request, db: Session = Depends(get_db)):

    classes = db.query(Class).all()

    for class_data in classes:
        student_count = db.query(Student).filter(
            Student.class_and_standard == class_data.class_name,
            Student.section == class_data.section,
            Student.academic_year == class_data.academic_year
        ).count()

        class_data.student_count = student_count

    return templates.TemplateResponse(
        request=request,
        name="classes/class_list.html",
        context={"classes": classes}
    )


@router.get("/add", response_class=HTMLResponse)
def add_class_page(request: Request,db:Session = Depends(get_db)):

    teachers = db.query(Teacher).all()

    return templates.TemplateResponse(
        request=request,
        name="classes/add_class.html",
        context={"teachers":teachers}
    )

@router.post("/add")
def add_class(
    class_name: str = Form(...),
    section: str = Form(...),
    academic_year: str = Form(...),
    class_teacher: str = Form(...),
    room_number: str = Form(...),
    
    db: Session = Depends(get_db)
):
    new_class = Class(
        class_name=class_name,
        section=section,
        academic_year=academic_year,
        class_teacher=class_teacher,
        room_number=room_number,
        
    )

    try:
        db.add(new_class)
        db.commit()
        db.refresh(new_class)

    except Exception as e:
        db.rollback()
        print("Error:", e)

        teachers = db.query(Teacher).all()

        return templates.TemplateResponse(
            request=Request,
            name="classes/add_class.html",
            content={"teachers":teachers,
                "message":"Class could not be added."},
            status_code=400
        )

    return RedirectResponse(
        url="/classes/list",
        status_code=303
    )


@router.get("/edit/{class_id}", response_class=HTMLResponse)
def edit_class_page(
    class_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    class_data = db.query(Class).filter(
        Class.class_id == class_id
    ).first()

    if class_data is None:
        return HTMLResponse(
            content="Class not found",
            status_code=404
        )

    return templates.TemplateResponse(
        request=request,
        name="classes/edit_class.html",
        context={"class_data": class_data}
    )

@router.post("/edit/{class_id}")
def update_class(
    class_id: int,
    class_name: str = Form(...),
    section: str = Form(...),
    academic_year: str = Form(...),
    class_teacher: str = Form(...),
    room_number: str = Form(...),
    db: Session = Depends(get_db)
):
    class_data = db.query(Class).filter(
        Class.class_id == class_id
    ).first()

    if class_data:
        class_data.class_name = class_name
        class_data.section = section
        class_data.academic_year = academic_year
        class_data.class_teacher = class_teacher
        class_data.room_number = room_number

        db.commit()

    return RedirectResponse(
        url="/classes/list",
        status_code=303
    )



@router.post("/delete/{class_id}")
def delete_class(
    class_id: int,
    db: Session = Depends(get_db)
):
    class_data = db.query(Class).filter(
        Class.class_id == class_id
    ).first()

    if class_data:
        db.delete(class_data)
        db.commit()

    return RedirectResponse(
        url="/classes/list",
        status_code=303
    )



@router.get("/search", response_class=HTMLResponse)
def search_class(
    request: Request,
    class_name: str = "",
    db: Session = Depends(get_db)
):
    classes = db.query(Class).filter(
        Class.class_name == class_name
    ).all()

    return templates.TemplateResponse(
        request=request,
        name="classes/class_list.html",
        context={"classes": classes}
    )

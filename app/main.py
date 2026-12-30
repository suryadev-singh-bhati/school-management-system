
from fastapi import Depends, FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
from app.routes.auth import (AuthenticationRequired,get_current_user,router as auth_router,)
from app.models import User
from app.database import Base, engine
from app.routes.student import router as student_route
from app.routes import class_router
from fastapi.staticfiles import StaticFiles 
from app.routes import teacher_router
from app.routes import  attendance_router

app = FastAPI()
BASE_DIR = Path(__file__).resolve().parent
app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)

templates = Jinja2Templates(
    directory="app/templates"
)

Base.metadata.create_all(bind=engine)

app.include_router(
    auth_router,
    prefix="/auth",
    tags=["Authentication"]
    )

app.include_router(
    student_route,
    prefix="/students",
    tags=["Students"]
)

app.include_router(
    attendance_router.router,
    prefix="/attendance",
    tags=["Attendance"]
)


app.include_router(
    teacher_router.router,
    prefix="/teachers",
    tags=["Teachers"]
)

app.include_router(
    class_router.router,
    prefix="/classes",
    tags=["Classes"]
)


@app.exception_handler(AuthenticationRequired)
def authentication_required_handler(request: Request, exc: AuthenticationRequired):
    response = RedirectResponse(url="/auth/login-page", status_code=303)
    response.delete_cookie("access_token")
    return response


@app.get("/dashboard")
def dashboard_page(
    request: Request,
    current_user: User = Depends(get_current_user)
):

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "message": "Welcome to Student Management Dashboard"
        }
    )
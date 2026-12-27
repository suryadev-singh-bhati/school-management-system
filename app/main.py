
from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from pathlib import Path
from app.routes.auth import router as auth_router
from app.database import Base, engine
from app.routes.student import router as student_route
from fastapi.staticfiles import StaticFiles 
from app.routes.attendance_router import router as attendance_router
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
    attendance_router,
    prefix="/attendance",
    tags=["Attendance"]
)


@app.get("/dashboard")
def dashboard_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "message": "Welcome to Student Management Dashboard"
        }
    )
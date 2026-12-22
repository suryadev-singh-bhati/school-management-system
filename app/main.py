
from fastapi import FastAPI

from app.routes.auth import router as auth_router
from app.database import Base, engine
 

app = FastAPI(
    title="School Management System",
    description="School Management API"
)


Base.metadata.create_all(bind=engine)

app.include_router(
    auth_router,
    prefix="/auth",
    tags=["Authentication"]
    )

@app.get("/")

def home():
    return{
        "message":"Welcome to School Management System",
        "stutas": "Running successfully"
    }
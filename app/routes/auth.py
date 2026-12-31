
from fastapi import Form, Request, APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse,RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from sqlalchemy import or_
from jose import JWTError, jwt
from pwdlib import PasswordHash
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
import os

from app.database import get_db
from app.models import User
from app.schemas import  UserCreate


load_dotenv()

router = APIRouter()

templates = Jinja2Templates(directory="app/templates")

password_hash = PasswordHash.recommended()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)

security = HTTPBearer()


class AuthenticationRequired(Exception):
    pass


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    token = request.cookies.get("access_token")

    if not token or not SECRET_KEY:
        raise AuthenticationRequired()

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        sub = payload.get("sub")
        if sub is None:
            raise AuthenticationRequired()
        user_id = int(sub)
    except (JWTError, TypeError, ValueError):
        raise AuthenticationRequired()

    user = db.query(User).filter(User.user_id == user_id).first()
    if user is None:
        raise AuthenticationRequired()

    return user



def verify_password(plain_password: str, hashed_password: str):
    return password_hash.verify(
        plain_password,
        hashed_password
    )


def get_password_hash(password: str):
    return password_hash.hash(password)



def create_access_token(data: dict):
    to_encode = data.copy()


    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire})

    token = jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token




@router.get("/register-page", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html"
    )


@router.post("/register", response_class=HTMLResponse)
def register_user(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):

    data = UserCreate(
        username=username,
        email=email,
        password=password
    )

    existing_user = db.query(User).filter(
        or_(
            User.email == data.email,
            User.username == data.username
        )
    ).first()

    if existing_user:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={
                "message": "Username or Email already registered"
            },
            status_code=400
        )

    new_user = User(
        username=data.username,
        email=data.email,
        password=get_password_hash(data.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    response = RedirectResponse(
        url="/auth/login-page",
        status_code=303
    )
    return response


@router.get("/login-page",response_class=HTMLResponse)
def login_page(request:Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )


@router.post("/login",response_class=HTMLResponse)
def login(
    request:Request,
    username_or_email:str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        or_(
            User.email == username_or_email,
            User.username == username_or_email
        )
    ).first()

    if not user:
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"message":"User not fount. please register first."},
            status_code=401)
    

    if not verify_password(password,user.password):
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"message":"Invalid username/email or password"},
            status_code=401
        )


    access_token = create_access_token(
        data={
            "sub": str(user.user_id)
        }
    )

    response = RedirectResponse(
        url="/auth/dashboard",
        status_code=303
    )

    response.set_cookie(
        key="access_token",
        value=access_token,
        path="/",
        httponly=True,
        secure=False,
        samesite="lax"
    )

    return response


@router.get("/dashboard", response_class=HTMLResponse)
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

@router.get("/logout")
def logout():
    response = RedirectResponse(
        url="/auth/login-page",
        status_code=303
    )

    response.delete_cookie(
        key="access_token",
        path="/",
        httponly=True,
        secure=False,
        samesite="lax"
    )
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"

    return response

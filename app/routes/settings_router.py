from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.routes.auth import get_current_user, get_password_hash, verify_password

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

email_adapter = TypeAdapter(EmailStr)

SUCCESS_MESSAGES = {
    "profile_updated": "Profile updated successfully.",
    "password_updated": "Password changed successfully.",
}


def render_settings_page(
    request: Request,
    user: User,
    success_message: str = "",
    error_message: str = "",
    active_tab: str = "profile",
    status_code: int = 200,
):
    return templates.TemplateResponse(
        request=request,
        name="settings/settings.html",
        context={
            "user": user,
            "success_message": success_message,
            "error_message": error_message,
            "active_tab": active_tab,
        },
        status_code=status_code,
    )


@router.get("/", response_class=HTMLResponse)
def settings_page(
    request: Request,
    msg: str = "",
    current_user: User = Depends(get_current_user),
):
    success_message = SUCCESS_MESSAGES.get(msg, "")
    active_tab = "password" if msg == "password_updated" else "profile"
    return render_settings_page(
        request=request,
        user=current_user,
        success_message=success_message,
        active_tab=active_tab,
    )


@router.post("/profile", response_class=HTMLResponse)
def update_profile(
    request: Request,
    name: str = Form(""),
    username: str = Form(...),
    email: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    clean_name = name.strip()
    clean_username = username.strip()
    clean_email = email.strip()

    if len(clean_name) > 75:
        return render_settings_page(
            request=request,
            user=current_user,
            error_message="Full name must be 75 characters or less.",
            status_code=400,
        )

    if len(clean_username) < 3 or len(clean_username) > 50:
        return render_settings_page(
            request=request,
            user=current_user,
            error_message="Username must be between 3 and 50 characters.",
            status_code=400,
        )

    try:
        clean_email = str(email_adapter.validate_python(clean_email))
    except ValidationError:
        return render_settings_page(
            request=request,
            user=current_user,
            error_message="Please enter a valid email address.",
            status_code=400,
        )

    existing_user = (
        db.query(User)
        .filter(
            and_(
                User.user_id != current_user.user_id,
                or_(User.username == clean_username, User.email == clean_email),
            )
        )
        .first()
    )

    if existing_user:
        return render_settings_page(
            request=request,
            user=current_user,
            error_message="Username or email is already in use by another account.",
            status_code=400,
        )

    try:
        current_user.name = clean_name or None
        current_user.username = clean_username
        current_user.email = clean_email
        db.commit()
        db.refresh(current_user)
    except Exception:
        db.rollback()
        return render_settings_page(
            request=request,
            user=current_user,
            error_message="Could not update profile. Please try again.",
            status_code=400,
        )

    return RedirectResponse(url="/settings/?msg=profile_updated", status_code=303)


@router.post("/password", response_class=HTMLResponse)
def change_password(
    request: Request,
    current_password: str = Form(...),
    new_password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not verify_password(current_password, current_user.password):
        return render_settings_page(
            request=request,
            user=current_user,
            error_message="Current password is incorrect.",
            active_tab="password",
            status_code=400,
        )

    if len(new_password) < 8:
        return render_settings_page(
            request=request,
            user=current_user,
            error_message="New password must be at least 8 characters long.",
            active_tab="password",
            status_code=400,
        )

    if new_password != confirm_password:
        return render_settings_page(
            request=request,
            user=current_user,
            error_message="New password and confirm password do not match.",
            active_tab="password",
            status_code=400,
        )

    try:
        current_user.password = get_password_hash(new_password)
        db.commit()
        db.refresh(current_user)
    except Exception:
        db.rollback()
        return render_settings_page(
            request=request,
            user=current_user,
            error_message="Could not change password. Please try again.",
            active_tab="password",
            status_code=400,
        )

    return RedirectResponse(url="/settings/?msg=password_updated", status_code=303)

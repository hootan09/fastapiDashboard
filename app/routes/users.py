from math import ceil

from fastapi import APIRouter, Request, Depends, Query, HTTPException
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from fastapi import Form
from fastapi.responses import RedirectResponse
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models.user import User
from app.security.auth import require_admin
from app.services.user_service import (
    get_users,
    get_user_by_id,
    create_user,
    username_exists,
    email_exists,
)


router = APIRouter()

templates = Jinja2Templates(directory="app/templates")


@router.get("/users")
def users_list(
    request: Request,
    search: str = Query(default="", max_length=100),
    page: int = Query(default=1, ge=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    page_size = 10

    users, total = get_users(
        db=db,
        search=search,
        page=page,
        page_size=page_size,
    )

    total_pages = max(1, ceil(total / page_size))

    # Prevent requests for pages beyond the last page.
    if page > total_pages:
        page = total_pages

        users, total = get_users(
            db=db,
            search=search,
            page=page,
            page_size=page_size,
        )

    success = None

    if request.query_params.get("created") == "1":
        success = "User created successfully."

    return templates.TemplateResponse(
        request=request,
        name="users/list.html",
        context={
            "user": current_user,
            "users": users,
            "search": search,
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": total_pages,
            "page_title": "Users",
            "active_page": "users",
            "error": None,
            "success": success,
        },
    )

@router.get("/users/create")
def create_user_page(
    request: Request,
    current_user: User = Depends(require_admin),
):
    return render_create_user(
        request=request,
        current_user=current_user,
    )


@router.post("/users/create")
def create_user_action(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    is_active: bool = Form(default=False),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    username = username.strip()
    email = email.strip().lower()

    form_data = {
        "username": username,
        "email": email,
        "is_active": is_active,
    }

    # Username validation
    if len(username) < 3 or len(username) > 50:
        return render_create_user(
            request,
            current_user,
            "Username must be between 3 and 50 characters.",
            form_data,
        )

    if not username.replace("_", "").replace("-", "").isalnum():
        return render_create_user(
            request,
            current_user,
            "Username can contain only letters, numbers, underscores, and hyphens.",
            form_data,
        )

    # Email validation
    if len(email) > 255 or "@" not in email:
        return render_create_user(
            request,
            current_user,
            "Please enter a valid email address.",
            form_data,
        )

    # Password validation
    if len(password) < 5:
        return render_create_user(
            request,
            current_user,
            "Password must contain at least 5 characters.",
            form_data,
        )

    if len(password) > 1024:
        return render_create_user(
            request,
            current_user,
            "Password is too long.",
            form_data,
        )

    if password != confirm_password:
        return render_create_user(
            request,
            current_user,
            "Passwords do not match.",
            form_data,
        )

    # Duplicate username
    if username_exists(db, username):
        return render_create_user(
            request,
            current_user,
            "This username is already registered.",
            form_data,
        )

    # Duplicate email
    if email_exists(db, email):
        return render_create_user(
            request,
            current_user,
            "This email address is already registered.",
            form_data,
        )

    try:
        create_user(
            db=db,
            username=username,
            email=email,
            password=password,
            is_active=is_active,
        )

    except IntegrityError:
        db.rollback()

        return render_create_user(
            request,
            current_user,
            "Username or email is already in use.",
            form_data,
        )

    return RedirectResponse(
        url="/users?created=1",
        status_code=303,
    )


@router.get("/users/{user_id}")
def user_details(
    user_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    selected_user = get_user_by_id(db, user_id)

    if selected_user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    return templates.TemplateResponse(
        request=request,
        name="users/detail.html",
        context={
            "user": current_user,
            "selected_user": selected_user,
            "page_title": "User Details",
            "active_page": "users",
            "error": None,
            "success": None,
        },
    )

def render_create_user(
    request: Request,
    current_user: User,
    error: str | None = None,
    form_data: dict | None = None,
):
    return templates.TemplateResponse(
        request=request,
        name="users/create.html",
        context={
            "user": current_user,
            "page_title": "Create User",
            "active_page": "create_user",
            "error": error,
            "success": None,
            "form_data": form_data or {},
        },
    )
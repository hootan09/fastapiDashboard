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

from app.templates.context import template_context
from app.security.csrf import validate_csrf_token

from pydantic import ValidationError

from app.schemas.user import UserCreateSchema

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
    csrf_token: str = Form(...),
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    is_active: bool = Form(default=False),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    validate_csrf_token(request, csrf_token)
    username = username.strip()
    email = email.strip().lower()

    form_data = {
        "username": username,
        "email": email,
        "is_active": is_active,
    }

    form_data = {
        "username": username,
        "email": email,
        "is_active": is_active,
    }

    try:
        validated = UserCreateSchema(
            username=username,
            email=email,
            password=password,
            confirm_password=confirm_password,
            is_active=is_active,
        )

        validated.validate_password_confirmation()

    except ValidationError as exc:
        error = exc.errors()[0]["msg"]

        return render_create_user(
            request,
            current_user,
            error,
            form_data,
        )

    except ValueError as exc:
        return render_create_user(
            request,
            current_user,
            str(exc),
            form_data,
        )
    username = validated.username
    email = str(validated.email)
    is_active = validated.is_active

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
    context = {
        "user": current_user,
        "page_title": "Create User",
        "active_page": "create_user",
        "error": error,
        "success": None,
        "form_data": form_data or {},
    }

    context.update(template_context(request))

    return templates.TemplateResponse(
        request=request,
        name="users/create.html",
        context=context,
    )
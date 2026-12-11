from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.user_service import get_user_by_username
from app.security.password import verify_password
from app.security.csrf import validate_csrf_token
from app.templates.context import template_context


router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


def render_login(
    request: Request,
    error: str | None = None,
    status_code: int = 200,
):
    context = {
        "error": error,
        "success": None,
    }

    context.update(template_context(request))

    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context=context,
        status_code=status_code,
    )


@router.get("/login")
def login_page(request: Request):
    if request.session.get("user_id"):
        return RedirectResponse(
            url="/dashboard",
            status_code=303,
        )

    return render_login(request)


@router.post("/login")
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    csrf_token: str = Form(default=""),
    db: Session = Depends(get_db),
):
    validate_csrf_token(request, csrf_token)

    user = get_user_by_username(db, username)

    if (
        not user
        or not user.is_active
        or not verify_password(password, user.password)
    ):
        return render_login(
            request,
            error="Invalid username or password.",
            status_code=401,
        )

    request.session.clear()
    request.session["user_id"] = user.id

    return RedirectResponse(
        url="/dashboard",
        status_code=303,
    )


@router.post("/logout")
def logout(
    request: Request,
    csrf_token: str = Form(default=""),
):
    validate_csrf_token(request, csrf_token)

    request.session.clear()

    return RedirectResponse(
        url="/login",
        status_code=303,
    )
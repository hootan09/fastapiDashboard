from fastapi import (
    APIRouter,
    Request,
    Depends,
    Form,
)
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.user_service import get_user_by_username
from app.security.password import verify_password


router = APIRouter()

templates = Jinja2Templates(
    directory="app/templates"
)


@router.get("/login")
async def login_page(request: Request):

    if request.session.get("user_id"):
        return RedirectResponse(
            url="/dashboard",
            status_code=303,
        )

    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={
            "error": None,
        },
    )


@router.post("/login")
async def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    user = get_user_by_username(db, username)
    
    if (
        not user
        or not user.is_active
        or not verify_password(password, user.password)
    ):
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={
                "error": "Invalid username or password.",
            },
            status_code=401,
        )

    # Prevent session fixation by replacing the old session.
    request.session.clear()

    # Store only the user's ID.
    request.session["user_id"] = user.id

    return RedirectResponse(
        url="/dashboard",
        status_code=303,
    )


@router.post("/logout")
async def logout(request: Request):

    request.session.clear()

    return RedirectResponse(
        url="/login",
        status_code=303,
    )
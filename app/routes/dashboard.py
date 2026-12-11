from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.security.auth import require_user
from app.services.user_service import get_user_statistics

from app.templates.context import template_context

router = APIRouter()

templates = Jinja2Templates(directory="app/templates")


@router.get("/dashboard")
def dashboard(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
):
    stats = get_user_statistics(db)

    context = {
    "user": user,
    "page_title": "Dashboard",
    "active_page": "dashboard",
    "stats": stats,
    "error": None,
    "success": None,
}

    context.update(template_context(request))

    return templates.TemplateResponse(
        request=request,
        name="dashboard/index.html",
        context=context,
    )
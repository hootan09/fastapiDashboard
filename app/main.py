from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse

from starlette.middleware.sessions import SessionMiddleware

from app.config import settings
from app.database import engine, Base
from app.models.user import User
from app.routes import auth
from app.security.auth import require_user

from app.routes import auth, dashboard, users

from fastapi import Request, HTTPException
from fastapi.responses import HTMLResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from fastapi.responses import HTMLResponse, RedirectResponse

from app.logging_config import configure_logging
configure_logging()

@asynccontextmanager
async def lifespan(app: FastAPI):

    # Application startup logic can go here.

    yield
    # Application shutdown logic can go here.

app = FastAPI(
    title="Admin Dashboard",
    description="FastAPI Admin Dashboard",
    version="1.0.0",
    lifespan=lifespan,
)

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException,
):
    # Preserve redirects from authentication dependencies.
    if exc.status_code in (301, 302, 303, 307, 308):
        location = (exc.headers or {}).get("Location", "/")

        return RedirectResponse(
            url=location,
            status_code=exc.status_code,
        )

    if exc.status_code == 403:
        template_name = "errors/403.html"

    elif exc.status_code == 404:
        template_name = "errors/404.html"

    else:
        return HTMLResponse(
            content="An error occurred.",
            status_code=exc.status_code,
        )

    context = {
        "user": None,
        "page_title": "Error",
        "active_page": "",
        "error": None,
        "success": None,
        "csrf_token": "",
    }

    return templates.TemplateResponse(
        request=request,
        name=template_name,
        context=context,
        status_code=exc.status_code,
    )

@app.exception_handler(Exception)
async def server_error_handler(
    request: Request,
    exc: Exception,
):
    # Log the exception on the server.
    import logging

    logging.exception("Unexpected application error", exc_info=exc)

    context = {
        "user": None,
        "page_title": "Server Error",
        "active_page": "",
        "error": None,
        "success": None,
        "csrf_token": "",
    }

    return templates.TemplateResponse(
        request=request,
        name="errors/500.html",
        context=context,
        status_code=500,
    )

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    session_cookie="admin_session",
    max_age=settings.SESSION_MAX_AGE,
    same_site="lax",
    https_only=settings.SESSION_HTTPS_ONLY,  # Development only
)

# Static files configuration
app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static",
)

# Jinja2 configuration
templates = Jinja2Templates(directory="app/templates")

# Register authentication routes
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(users.router)

@app.get("/")
def home():
        return RedirectResponse(
        url="/login",
        status_code=303,
    )

# @app.get("/protected")
# def protected_page(
#     user: User = Depends(require_user),
# ):
#     return {
#         "message": "You are authenticated",
#         "username": user.username,
#     }

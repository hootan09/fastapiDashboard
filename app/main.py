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

@asynccontextmanager
async def lifespan(app: FastAPI):

    # Create database tables
    Base.metadata.create_all(bind=engine)

    yield

app = FastAPI(
    title="Admin Dashboard",
    description="FastAPI Admin Dashboard",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    session_cookie="admin_session",
    max_age=60 * 60 * 8,
    same_site="lax",
    https_only=False,  # Development only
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

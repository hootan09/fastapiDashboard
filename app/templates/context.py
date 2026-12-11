from fastapi import Request

from app.security.csrf import generate_csrf_token


def template_context(request: Request) -> dict:
    return {
        "csrf_token": generate_csrf_token(request),
    }
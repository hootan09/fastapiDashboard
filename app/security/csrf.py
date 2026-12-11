import secrets

from fastapi import Request, HTTPException, status


CSRF_SESSION_KEY = "_csrf_token"


def generate_csrf_token(request: Request) -> str:
    token = request.session.get(CSRF_SESSION_KEY)

    if not token:
        token = secrets.token_urlsafe(32)
        request.session[CSRF_SESSION_KEY] = token

    return token


def validate_csrf_token(
    request: Request,
    submitted_token: str | None,
) -> None:

    session_token = request.session.get(CSRF_SESSION_KEY)

    if (
        not session_token
        or not submitted_token
        or not secrets.compare_digest(
            session_token,
            submitted_token,
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid or missing CSRF token.",
        )
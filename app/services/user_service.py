from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models.user import User
from app.security.password import hash_password


def create_user(
    db: Session,
    username: str,
    email: str,
    password: str,
    is_active: bool = True,
) -> User:

    user = User(
        username=username,
        email=email,
        password=hash_password(password),
        is_active=is_active,
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)

        return user

    except Exception:
        db.rollback()
        raise


def get_user_by_username(
    db: Session,
    username: str,
) -> User | None:

    return db.query(User).filter(User.username == username).first()


def get_user_by_email(
    db: Session,
    email: str,
) -> User | None:

    return db.query(User).filter(User.email == email).first()


def get_user_statistics(db: Session) -> dict[str, int]:
    total_users = db.query(User).count()

    active_users = db.query(User).filter(User.is_active.is_(True)).count()

    inactive_users = db.query(User).filter(User.is_active.is_(False)).count()

    return {
        "total": total_users,
        "active": active_users,
        "inactive": inactive_users,
    }


def get_users(
    db: Session,
    search: str | None = None,
    page: int = 1,
    page_size: int = 10,
):
    query = db.query(User)

    if search:
        search_term = f"%{search.strip()}%"

        query = query.filter(
            or_(
                User.username.ilike(search_term),
                User.email.ilike(search_term),
            )
        )

    total = query.count()

    users = (
        query.order_by(User.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return users, total


def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.query(User).filter(User.id == user_id).first()

def username_exists(db: Session, username: str) -> bool:
    return (
        db.query(User)
        .filter(User.username == username)
        .first()
        is not None
    )


def email_exists(db: Session, email: str) -> bool:
    return (
        db.query(User)
        .filter(User.email == email)
        .first()
        is not None
    )
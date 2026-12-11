import sys

from app.database import SessionLocal
from app.services.user_service import get_user_by_username


def promote_user(username: str):
    db = SessionLocal()

    try:
        user = get_user_by_username(db, username)

        if user is None:
            print(f"User '{username}' was not found.")
            return

        user.role = "admin"

        db.commit()

        print(f"User '{username}' is now an administrator.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: uv run python promote_admin.py USERNAME")
        raise SystemExit(1)

    promote_user(sys.argv[1])
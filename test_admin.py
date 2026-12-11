from app.database import SessionLocal
from app.services.user_service import get_user_by_username
from app.security.password import verify_password


db = SessionLocal()

try:
    user = get_user_by_username(db, "admin")

    if user is None:
        print("Admin account not found!")

    else:
        print("Admin account found!")
        print("Username:", user.username)
        print("Email:", user.email)
        print("Active:", user.is_active)

finally:
    db.close()
from getpass import getpass

from app.database import SessionLocal, Base, engine
from app.models.user import User
from app.services.user_service import (
    create_user,
    get_user_by_username,
    get_user_by_email,
)

Base.metadata.create_all(bind=engine)

def main():

    db = SessionLocal()

    try:
        print("Create Administrator Account")
        print("-----------------------------")

        username = input("Username: ").strip()
        email = input("Email: ").strip()

        password = getpass("Password: ")
        confirm_password = getpass("Confirm password: ")

        if not username or not email or not password:
            print("All fields are required.")
            return

        if len(password) < 5:
            print("Password must contain at least 5 characters.")
            return

        if password != confirm_password:
            print("Passwords do not match.")
            return

        if get_user_by_username(db, username):
            print("Username already exists.")
            return

        if get_user_by_email(db, email):
            print("Email already exists.")
            return

        user = create_user(
            db=db,
            username=username,
            email=email,
            password=password,
        )

        print()
        print("Administrator created successfully!")
        print(f"User ID: {user.id}")
        print(f"Username: {user.username}")

    finally:
        db.close()


if __name__ == "__main__":
    main()
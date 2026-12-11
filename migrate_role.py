from sqlalchemy import inspect, text

from app.database import engine, Base
from app.models.user import User


# Create missing tables, if necessary.
Base.metadata.create_all(bind=engine)


# Inspect the existing users table.
inspector = inspect(engine)

columns = {
    column["name"]
    for column in inspector.get_columns("users")
}


if "role" not in columns:

    with engine.begin() as connection:
        connection.execute(
            text(
                """
                ALTER TABLE users
                ADD COLUMN role VARCHAR(20)
                NOT NULL DEFAULT 'user'
                """
            )
        )

    print("Successfully added the role column.")

else:
    print("The role column already exists.")
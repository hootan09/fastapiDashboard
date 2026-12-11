from sqlalchemy import inspect

from app.database import engine

inspector = inspect(engine)

tables = inspector.get_table_names()

print("Database tables:", tables)

assert "users" in tables

print("Database initialized successfully!")
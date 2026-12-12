### FastApi Dashboard Template

#### http://localhost:8000/login
#### username: admin
#### password: admin

#### Run:

```sh
uv sync
uv run fastapi dev app/main.py
```

#### Create Admin User by cli
```sh
uv run python create_admin_cli.py
```

#### Promote Admin
```sh
uv run python promote_admin.py <<your_username>>
```

#### Test DataBase Tables
```sh
# move from tmp to root folder
uv run python test_database.py
```

#### Test Password with hash
```sh
# move from tmp to root folder
uv run python test_password.py
```

#### Test Admin in DB
```sh
# move from tmp to root folder
uv run python test_admin.py
```

#### Create Secret key
```sh
uv run python -c "import secrets; print(secrets.token_urlsafe(32))"

#.env
#SECRET_KEY=your-generated-secret-key
```

#### Migrate Role cli
```sh
uv run alembic init migrations
uv run alembic revision --autogenerate -m "initial schema"
#Test the migration against the temporary database.
uv run alembic upgrade head
uv run alembic stamp head


# Whenever you change a model, generate a migration:
uv run alembic revision --autogenerate -m "add user profile fields"
# Review the generated migration, then apply it:
uv run alembic upgrade head
```

## Docker & Docker compose
```sh
docker compose build
#Run database migrations
docker compose run --rm web uv run alembic upgrade head
# Start Application
docker compose up -d
# View Logs
docker compose logs -f web
# Stop Application
docker compose down
```

![admin panel](/app/tmp//admin.png?raw=true "Title")
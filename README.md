### FastApi Dashboard Template

#### Run:

```sh
uv sync
uv run fastapi dev app/main.py
```

#### Test DataBase Tables
```sh
uv run python test_database.py
```

#### Create Admin User by cli
```sh
uv run python create_admin_cli.py
```

#### Test Password with hash
```sh
uv run python test_password.py
```

#### Test Admin in DB
```sh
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
uv run python migrate_role.py
```

#### Promote Admin
```sh
uv run python promote_admin.py <<your_username>>
```

![admin panel](/app/tmp//admin.png?raw=true "Title")
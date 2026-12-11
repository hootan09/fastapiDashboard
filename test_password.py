from app.security.password import (
    hash_password,
    verify_password,
)


password = "MyStrongPassword123!"

# Hash password
hashed = hash_password(password)

print("Original password:", password)
print("Hashed password:", hashed)

# Verify correct password
assert verify_password(password, hashed)

# Verify incorrect password
assert not verify_password(
    "WrongPassword123!",
    hashed,
)

print("Password verification successful!")
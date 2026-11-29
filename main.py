import csv
import hashlib
import secrets
from pathlib import Path

from fastapi import FastAPI, HTTPException

from schemas import UserIn, UserOut

CSV_PATH = Path(__file__).with_name("users.csv")
CSV_FIELDS = ("name", "email", "password_hash")
PASSWORD_HASH_ITERATIONS = 600_000

app = FastAPI(
    title="FastAPI Starter",
    description="A minimal FastAPI application.",
    version="0.1.0",
)

#
@app.get("/api/users", response_model=UserOut)
async def get_user():
    return UserOut(name="Example User", email="user@example.com")


@app.get("/api/users/typed")
async def get_user_typed() -> UserOut:
    return UserOut(name="Example User", email="user@example.com")


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_HASH_ITERATIONS,
    )
    return f"pbkdf2_sha256${PASSWORD_HASH_ITERATIONS}${salt.hex()}${password_hash.hex()}"


@app.post("/api/users")
def create_user(user: UserIn) -> UserOut:
    try:
        with CSV_PATH.open("a", newline="", encoding="utf-8") as csv_file:
            csv_file.seek(0, 2)
            writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
            if csv_file.tell() == 0:
                writer.writeheader()
            writer.writerow(
                {
                    "name": user.name,
                    "email": str(user.email),
                    "password_hash": hash_password(user.password),
                }
            )
    except OSError as error:
        raise HTTPException(
            status_code=500,
            detail="Could not save user data.",
        ) from error

    return UserOut(name=user.name, email=user.email)

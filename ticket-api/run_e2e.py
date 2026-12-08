import getpass
import os
import secrets
from pathlib import Path

from pydantic import ValidationError

API_DIRECTORY = Path(__file__).resolve().parent
E2E_DATABASE_PATH = API_DIRECTORY / "e2e-test.db"
DEFAULT_API_PORT = 8000

os.chdir(API_DIRECTORY)
os.environ["DATABASE_URL"] = "sqlite:///./e2e-test.db"
os.environ["JWT_SECRET_KEY"] = secrets.token_urlsafe(48)

from sqlalchemy import or_

from database import Base, SessionLocal, engine
from models import User
from schemas import UserRegistrationCreate
from security import hash_password


def _validate_e2e_database() -> None:
    if engine.url.get_backend_name() != "sqlite":
        raise RuntimeError("Browser-test setup requires its isolated SQLite database")

    database_path = Path(engine.url.database or "").resolve()
    if database_path != E2E_DATABASE_PATH.resolve():
        raise RuntimeError("Refusing to provision an account outside the E2E database")


def _prompt_for_account() -> tuple[UserRegistrationCreate, str]:
    name = input("Browser-test employee name: ").strip()
    email = input("Browser-test employee email: ").strip()
    password = getpass.getpass("Browser-test password (not displayed): ")
    confirmation = getpass.getpass("Confirm browser-test password: ")

    if password != confirmation:
        raise SystemExit("Passwords did not match; no account was created.")

    try:
        account = UserRegistrationCreate.model_validate(
            {"name": name, "email": email, "password": password}
        )
    except ValidationError:
        raise SystemExit(
            "Invalid account details; check the name, email, and password requirements."
        ) from None

    return account, password


def _provision_account(account: UserRegistrationCreate, password: str) -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        matches = (
            db.query(User)
            .filter(
                or_(User.name == account.name, User.email == account.email)
            )
            .all()
        )
        if matches:
            if (
                len(matches) != 1
                or matches[0].name != account.name
                or matches[0].email != account.email
                or matches[0].role != "employee"
            ):
                raise SystemExit(
                    "That identity conflicts with an existing E2E database account."
                )
            user = matches[0]
            user.hashed_password = hash_password(password)
        else:
            db.add(
                User(
                    name=account.name,
                    email=account.email,
                    hashed_password=hash_password(password),
                    role="employee",
                )
            )
        db.commit()
    finally:
        db.close()


def main() -> None:
    _validate_e2e_database()
    try:
        api_port = int(os.environ.get("E2E_API_PORT", DEFAULT_API_PORT))
    except ValueError:
        raise SystemExit("E2E_API_PORT must be a valid TCP port.") from None
    if not 1 <= api_port <= 65535:
        raise SystemExit("E2E_API_PORT must be between 1 and 65535.")

    account, password = _prompt_for_account()
    _provision_account(account, password)

    print("Browser-test employee is ready in the isolated E2E database.")
    print(f"API listening on http://127.0.0.1:{api_port}; press Ctrl+C to stop.")

    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=api_port)


if __name__ == "__main__":
    main()

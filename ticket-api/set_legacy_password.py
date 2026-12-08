import argparse
from getpass import getpass

from database import SessionLocal
from models import User
from security import hash_password


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Set a password for a legacy user with no stored password."
    )
    parser.add_argument("email", help="Email address of the existing user")
    email = parser.parse_args().email

    password = getpass("New password (at least 8 characters): ")
    confirmation = getpass("Confirm password: ")
    if len(password) < 8:
        parser.error("Password must contain at least 8 characters.")
    if password != confirmation:
        parser.error("Passwords do not match.")

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).one_or_none()
        if user is None:
            parser.error("No user with that email exists.")
        if user.hashed_password is not None:
            parser.error("That account already has a password.")
        user.hashed_password = hash_password(password)
        db.commit()
        print(f"Password set for {user.email}; only an Argon2 hash was stored.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()

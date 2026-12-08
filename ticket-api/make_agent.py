import argparse

from database import SessionLocal
from models import User


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Promote an existing registered user to agent."
    )
    parser.add_argument("email", help="Email address of the account to promote")
    email = parser.parse_args().email

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).one_or_none()
        if user is None:
            parser.error("No user with that email exists; register the account first.")
        if user.hashed_password is None:
            parser.error("That account has no password; register it before promotion.")
        user.role = "agent"
        db.commit()
        print(f"Promoted {user.email} to agent.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()

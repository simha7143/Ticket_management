from pwdlib import PasswordHash
from pwdlib.exceptions import HashVerificationError, UnknownHashError


# Keep one recommended Argon2 configuration for both password creation and
# verification (for example, when a login endpoint is added).
password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    try:
        return password_hash.verify(password, hashed_password)
    except (HashVerificationError, UnknownHashError):
        # Invalid or unsupported stored hashes must fail closed.
        return False

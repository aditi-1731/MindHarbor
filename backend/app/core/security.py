import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Optional
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from jose import JWTError, jwt
from app.core.config import settings

# Initialize Argon2 password hasher (for low-entropy human passwords)
ph = PasswordHasher()


def hash_password(password: str) -> str:
    """Hash password using Argon2."""
    return ph.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against Argon2 hash."""
    try:
        return ph.verify(hashed_password, plain_password)
    except (VerifyMismatchError, Exception):
        return False


def generate_refresh_token() -> str:
    """Generate a high-entropy opaque refresh token (not a JWT)."""
    return secrets.token_urlsafe(32)


def hash_token(raw_token: str) -> str:
    """
    Hash a high-entropy opaque token with SHA-256 for database storage.
    SHA-256 is appropriate here because the token is cryptographically random.
    """
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def create_access_token(subject: str | Any, expires_delta: Optional[timedelta] = None) -> str:
    """Generate a short-lived signed JWT access token."""
    now = datetime.now(timezone.utc)
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode = {
        "exp": expire,
        "sub": str(subject),
        "iat": now,
        "type": "access",
    }
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> Optional[str]:
    """Decode access token and return subject (user_id) if valid."""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        if payload.get("type") != "access":
            return None
        user_id: Optional[str] = payload.get("sub")
        return user_id
    except JWTError:
        return None

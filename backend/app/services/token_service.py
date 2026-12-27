import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import generate_refresh_token, hash_token
from app.models.refresh_token import RefreshToken


class InvalidRefreshTokenError(ValueError):
    """Raised when a refresh token is missing, malformed, expired, or revoked."""


class RefreshTokenReuseError(InvalidRefreshTokenError):
    """Raised when a previously revoked refresh token is presented (potential theft)."""


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def create_refresh_token(
    db: Session,
    user_id: int,
    family_id: Optional[uuid.UUID] = None,
    expires_delta: Optional[timedelta] = None,
) -> Tuple[str, RefreshToken]:
    """Create and persist a hashed opaque refresh token, returning (raw_token, row)."""
    raw_token = generate_refresh_token()
    token_hash = hash_token(raw_token)
    expires_at = _utc_now() + (
        expires_delta if expires_delta is not None else timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )

    row = RefreshToken(
        user_id=user_id,
        token_hash=token_hash,
        family_id=family_id or uuid.uuid4(),
        expires_at=expires_at,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return raw_token, row


def revoke_token_family(db: Session, family_id: uuid.UUID) -> int:
    """Revoke every active refresh token in a family (used on reuse detection)."""
    now = _utc_now()
    count = (
        db.query(RefreshToken)
        .filter(RefreshToken.family_id == family_id, RefreshToken.revoked_at.is_(None))
        .update({"revoked_at": now}, synchronize_session="fetch")
    )
    db.commit()
    return count


def revoke_refresh_token(db: Session, raw_token: str) -> bool:
    """Revoke a single refresh token by raw value (used on logout)."""
    if not raw_token:
        return False
    row = db.query(RefreshToken).filter(RefreshToken.token_hash == hash_token(raw_token)).first()
    if row is None or row.revoked_at is not None:
        return False
    row.revoked_at = _utc_now()
    db.commit()
    return True


def verify_and_rotate_refresh_token(db: Session, raw_token: str) -> Tuple[str, RefreshToken]:
    """
    Validate an opaque refresh token and rotate it atomically.
    - If a revoked token is presented, revoke the entire token family (reuse detection).
    - If valid, issue a new token in the same family and link old.replaced_by_id -> new.id.
    """
    if not raw_token:
        raise InvalidRefreshTokenError("Refresh token is missing.")

    token_hash = hash_token(raw_token)
    row = (
        db.query(RefreshToken)
        .filter(RefreshToken.token_hash == token_hash)
        .with_for_update()
        .first()
    )
    if row is None:
        raise InvalidRefreshTokenError("Invalid refresh token.")

    now = _utc_now()

    if row.revoked_at is not None:
        revoke_token_family(db, row.family_id)
        raise RefreshTokenReuseError("Refresh token reuse detected. Token family revoked.")

    expires_at = row.expires_at if row.expires_at.tzinfo else row.expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= now:
        row.revoked_at = now
        db.commit()
        raise InvalidRefreshTokenError("Refresh token has expired.")

    # Issue replacement token in the same family and revoke the old one
    new_raw = generate_refresh_token()
    new_row = RefreshToken(
        user_id=row.user_id,
        token_hash=hash_token(new_raw),
        family_id=row.family_id,
        expires_at=now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )
    db.add(new_row)
    db.flush()

    row.revoked_at = now
    row.replaced_by_id = new_row.id
    db.commit()
    db.refresh(new_row)
    return new_raw, new_row

from datetime import timedelta
import pytest
from sqlalchemy.orm import Session

from app.core.security import hash_password, hash_token
from app.models.refresh_token import RefreshToken
from app.models.user import User
from app.services.token_service import (
    InvalidRefreshTokenError,
    RefreshTokenReuseError,
    create_refresh_token,
    verify_and_rotate_refresh_token,
)


def _make_user(db: Session, email: str = "token-user@example.com") -> User:
    user = User(
        email=email,
        hashed_password=hash_password("StrongPass123!"),
        full_name="Token Tester",
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def test_hash_token_is_deterministic_and_not_raw():
    raw = "opaque-sample-token-value-123456"
    h1 = hash_token(raw)
    h2 = hash_token(raw)
    assert h1 == h2
    assert h1 != raw
    assert len(h1) == 64  # SHA-256 hex digest


def test_create_and_rotate_refresh_token(db_session: Session):
    user = _make_user(db_session, "rotate@example.com")
    raw_1, row_1 = create_refresh_token(db_session, user.id)

    assert row_1.token_hash == hash_token(raw_1)
    assert row_1.token_hash != raw_1
    assert row_1.revoked_at is None
    assert row_1.replaced_by_id is None

    raw_2, row_2 = verify_and_rotate_refresh_token(db_session, raw_1)
    db_session.refresh(row_1)

    assert raw_2 != raw_1
    assert row_2.family_id == row_1.family_id
    assert row_1.revoked_at is not None
    assert row_1.replaced_by_id == row_2.id

    # The newly rotated token must still work for another rotation
    raw_3, row_3 = verify_and_rotate_refresh_token(db_session, raw_2)
    assert raw_3 != raw_2
    assert row_3.family_id == row_1.family_id
    assert row_3.revoked_at is None


def test_expired_refresh_token_is_rejected(db_session: Session):
    user = _make_user(db_session, "expired@example.com")
    raw_expired, row_expired = create_refresh_token(
        db_session,
        user.id,
        expires_delta=timedelta(minutes=-5),
    )

    with pytest.raises(InvalidRefreshTokenError):
        verify_and_rotate_refresh_token(db_session, raw_expired)

    db_session.refresh(row_expired)
    assert row_expired.revoked_at is not None


def test_reuse_of_revoked_token_revokes_entire_family(db_session: Session):
    user = _make_user(db_session, "reuse@example.com")
    raw_1, row_1 = create_refresh_token(db_session, user.id)
    raw_2, row_2 = verify_and_rotate_refresh_token(db_session, raw_1)

    # Attacker or stale client replays the already-revoked raw_1
    with pytest.raises(RefreshTokenReuseError):
        verify_and_rotate_refresh_token(db_session, raw_1)

    # Entire family (including the active row_2) must now be revoked
    db_session.refresh(row_1)
    db_session.refresh(row_2)
    assert row_1.revoked_at is not None
    assert row_2.revoked_at is not None

    with pytest.raises(RefreshTokenReuseError):
        verify_and_rotate_refresh_token(db_session, raw_2)


def test_deleting_user_cascades_refresh_tokens(db_session: Session):
    user = _make_user(db_session, "cascade@example.com")
    _, row_1 = create_refresh_token(db_session, user.id)
    _, row_2 = create_refresh_token(db_session, user.id)
    family_ids = [row_1.id, row_2.id]

    db_session.delete(user)
    db_session.commit()

    remaining = db_session.query(RefreshToken).filter(RefreshToken.id.in_(family_ids)).all()
    assert remaining == []

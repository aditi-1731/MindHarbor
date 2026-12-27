from datetime import datetime, timedelta, timezone
import pytest
from sqlalchemy.orm import Session

from app.core.security import hash_password, hash_token
from app.models.refresh_token import RefreshToken
from app.models.user import User
from app.services.token_service import (
    InvalidRefreshTokenError,
    RefreshTokenReuseError,
    create_refresh_token,
    revoke_refresh_token,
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

    res_1 = verify_and_rotate_refresh_token(db_session, raw_1)
    db_session.refresh(row_1)
    row_2 = db_session.query(RefreshToken).filter(RefreshToken.id == row_1.replaced_by_id).first()

    assert res_1.in_grace is False
    assert res_1.user_id == user.id
    assert res_1.new_raw_token is not None
    assert res_1.new_raw_token != raw_1
    assert row_2 is not None
    assert row_2.family_id == row_1.family_id
    assert row_1.revoked_at is not None

    # The newly rotated token must still work for another rotation
    res_2 = verify_and_rotate_refresh_token(db_session, res_1.new_raw_token)
    assert res_2.in_grace is False
    assert res_2.new_raw_token is not None
    assert res_2.new_raw_token != res_1.new_raw_token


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


def test_within_grace_window_no_family_revocation(db_session: Session):
    user = _make_user(db_session, "grace-ok@example.com")
    raw_1, row_1 = create_refresh_token(db_session, user.id)
    res_1 = verify_and_rotate_refresh_token(db_session, raw_1)
    db_session.refresh(row_1)
    row_2 = db_session.query(RefreshToken).filter(RefreshToken.id == row_1.replaced_by_id).first()

    # Re-present raw_1 immediately (inside default 10s grace window)
    grace_res = verify_and_rotate_refresh_token(db_session, raw_1)
    assert grace_res.in_grace is True
    assert grace_res.user_id == user.id
    assert grace_res.new_raw_token is None

    # Active replacement must NOT be revoked
    db_session.refresh(row_2)
    assert row_2.revoked_at is None
    assert res_1.new_raw_token is not None


def test_outside_grace_window_revokes_entire_family(db_session: Session):
    user = _make_user(db_session, "grace-expired@example.com")
    raw_1, row_1 = create_refresh_token(db_session, user.id)
    res_1 = verify_and_rotate_refresh_token(db_session, raw_1)
    db_session.refresh(row_1)
    row_2 = db_session.query(RefreshToken).filter(RefreshToken.id == row_1.replaced_by_id).first()

    # Backdate row_1.revoked_at past the 10-second grace window
    row_1.revoked_at = datetime.now(timezone.utc) - timedelta(seconds=30)
    db_session.commit()

    with pytest.raises(RefreshTokenReuseError):
        verify_and_rotate_refresh_token(db_session, raw_1)

    db_session.refresh(row_2)
    assert row_2.revoked_at is not None

    with pytest.raises(RefreshTokenReuseError):
        verify_and_rotate_refresh_token(db_session, res_1.new_raw_token)


def test_logout_inside_grace_window_rejects_old_token_replay(db_session: Session):
    user = _make_user(db_session, "grace-logout@example.com")
    raw_1, row_1 = create_refresh_token(db_session, user.id)
    res_1 = verify_and_rotate_refresh_token(db_session, raw_1)

    # Logout revokes the replacement token inside the grace window
    assert revoke_refresh_token(db_session, res_1.new_raw_token) is True

    # Replaying old raw_1 must now be rejected (not granted grace)
    with pytest.raises(RefreshTokenReuseError):
        verify_and_rotate_refresh_token(db_session, raw_1)

    db_session.refresh(row_1)
    assert row_1.revoked_at is not None


def test_replacement_expired_or_revoked_rejects_grace(db_session: Session):
    user = _make_user(db_session, "grace-rep-expired@example.com")
    raw_1, row_1 = create_refresh_token(db_session, user.id)
    verify_and_rotate_refresh_token(db_session, raw_1)
    db_session.refresh(row_1)
    row_2 = db_session.query(RefreshToken).filter(RefreshToken.id == row_1.replaced_by_id).first()

    # Force replacement to be expired while old token is still inside grace window
    row_2.expires_at = datetime.now(timezone.utc) - timedelta(seconds=5)
    db_session.commit()

    with pytest.raises(RefreshTokenReuseError):
        verify_and_rotate_refresh_token(db_session, raw_1)

    db_session.refresh(row_2)
    assert row_2.revoked_at is not None


def test_deleting_user_cascades_refresh_tokens(db_session: Session):
    user = _make_user(db_session, "cascade@example.com")
    _, row_1 = create_refresh_token(db_session, user.id)
    _, row_2 = create_refresh_token(db_session, user.id)
    family_ids = [row_1.id, row_2.id]

    db_session.delete(user)
    db_session.commit()

    remaining = db_session.query(RefreshToken).filter(RefreshToken.id.in_(family_ids)).all()
    assert remaining == []

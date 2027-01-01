from datetime import datetime, timedelta, timezone
from jose import jwt
import pytest

from app.core.config import settings
from app.core.cookies import REFRESH_COOKIE_NAME, REFRESH_COOKIE_PATH
from app.core.security import hash_token
from app.models.chat import ChatMessage, ChatSession
from app.models.checkin import DailyCheckIn
from app.models.journal import JournalEntry
from app.models.mood import MoodEntry
from app.models.refresh_token import RefreshToken
from app.models.user import User

PASSWORD = "StrongPassword123!"
USER_EMAIL = "alice@example.com"


def _auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _register_user(client, email: str = USER_EMAIL, password: str = PASSWORD, full_name: str = "Alice"):
    res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "full_name": full_name},
    )
    return res


def _login_user(client, email: str = USER_EMAIL, password: str = PASSWORD):
    res = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    return res


def _assert_no_password_leak(payload: object) -> None:
    """Recursively verify that no response body contains password_hash or hashed_password."""
    forbidden_keys = {"password_hash", "hashed_password"}
    if isinstance(payload, dict):
        for key, value in payload.items():
            assert key not in forbidden_keys, f"Sensitive field '{key}' leaked in response"
            _assert_no_password_leak(value)
    elif isinstance(payload, list):
        for item in payload:
            _assert_no_password_leak(item)


def _assert_refresh_cookie_cleared(response) -> None:
    """Verify the response sends a Set-Cookie header that clears refresh_token."""
    set_cookies = response.headers.get_list("set-cookie")
    matching = [h for h in set_cookies if h.startswith(f"{REFRESH_COOKIE_NAME}=")]
    assert matching, f"Expected Set-Cookie header clearing '{REFRESH_COOKIE_NAME}', got: {set_cookies}"
    header = matching[0].lower()
    assert f"path={REFRESH_COOKIE_PATH}" in header
    assert "max-age=0" in header or f'{REFRESH_COOKIE_NAME}=""' in header or f"{REFRESH_COOKIE_NAME}=;" in header


# ---------------------------------------------------------------------------
# Register
# ---------------------------------------------------------------------------


def test_register_success_sets_httponly_cookie_and_returns_access_token(client):
    res = _register_user(client)
    assert res.status_code == 201
    body = res.json()
    _assert_no_password_leak(body)
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    assert isinstance(body["access_token"], str) and body["access_token"]

    set_cookies = res.headers.get_list("set-cookie")
    refresh_headers = [h for h in set_cookies if h.startswith(f"{REFRESH_COOKIE_NAME}=")]
    assert len(refresh_headers) == 1
    cookie_header = refresh_headers[0].lower()
    assert "httponly" in cookie_header
    assert f"path={REFRESH_COOKIE_PATH}" in cookie_header
    assert res.cookies.get(REFRESH_COOKIE_NAME)


def test_register_duplicate_email_rejected_case_insensitively(client):
    first = _register_user(client, email="dup@example.com")
    assert first.status_code == 201

    second = _register_user(client, email="DUP@Example.COM")
    assert second.status_code == 400
    assert "already exists" in second.json()["detail"].lower()


@pytest.mark.parametrize("bad_password", ["", "short", "1234567"])
def test_register_weak_or_invalid_password_rejected(client, bad_password):
    res = _register_user(client, email="weak@example.com", password=bad_password)
    assert res.status_code == 422


@pytest.mark.parametrize("bad_email", ["", "not-an-email", "missing@domain", "@example.com"])
def test_register_invalid_email_rejected(client, bad_email):
    res = _register_user(client, email=bad_email)
    assert res.status_code == 422


# ---------------------------------------------------------------------------
# Login & password_hash non-leakage
# ---------------------------------------------------------------------------


def test_login_success_and_sets_cookie(client):
    assert _register_user(client).status_code == 201
    client.cookies.clear()

    res = _login_user(client, email=USER_EMAIL.upper(), password=PASSWORD)
    assert res.status_code == 200
    body = res.json()
    _assert_no_password_leak(body)
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    assert res.cookies.get(REFRESH_COOKIE_NAME)


def test_login_unknown_email_and_wrong_password_return_identical_status_and_message(client):
    assert _register_user(client).status_code == 201
    client.cookies.clear()

    unknown = _login_user(client, email="nobody@example.com", password=PASSWORD)
    wrong_pw = _login_user(client, email=USER_EMAIL, password="WrongPassword999!")

    assert unknown.status_code == 401
    assert wrong_pw.status_code == 401
    assert unknown.json() == wrong_pw.json()


def test_no_auth_or_profile_response_contains_password_hash(client):
    reg = _register_user(client)
    assert reg.status_code == 201
    _assert_no_password_leak(reg.json())
    headers = _auth_header(reg.json()["access_token"])

    login = _login_user(client)
    assert login.status_code == 200
    _assert_no_password_leak(login.json())

    refresh = client.post("/api/v1/auth/refresh")
    assert refresh.status_code == 200
    _assert_no_password_leak(refresh.json())

    me = client.get("/api/v1/users/me", headers=headers)
    assert me.status_code == 200
    _assert_no_password_leak(me.json())

    patched = client.patch("/api/v1/users/me", headers=headers, json={"full_name": "Alice Updated"})
    assert patched.status_code == 200
    _assert_no_password_leak(patched.json())

    exported = client.get("/api/v1/auth/export", headers=headers)
    assert exported.status_code == 200
    _assert_no_password_leak(exported.json())


# ---------------------------------------------------------------------------
# Access token validation
# ---------------------------------------------------------------------------


def test_access_token_missing_header_returns_401(client):
    res = client.get("/api/v1/users/me")
    assert res.status_code == 401


@pytest.mark.parametrize(
    "auth_value",
    [
        "Bearer not-a-jwt",
        "Bearer a.b.c",
        "Basic dXNlcjpwYXNz",
        "Token something",
        "Bearer ",
    ],
)
def test_access_token_malformed_returns_401(client, auth_value):
    res = client.get("/api/v1/users/me", headers={"Authorization": auth_value})
    assert res.status_code == 401


def test_access_token_expired_returns_401(client):
    reg = _register_user(client)
    me = client.get("/api/v1/users/me", headers=_auth_header(reg.json()["access_token"]))
    user_id = me.json()["id"]

    now = datetime.now(timezone.utc)
    expired_token = jwt.encode(
        {"sub": str(user_id), "iat": now - timedelta(minutes=30), "exp": now - timedelta(minutes=1), "type": "access"},
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )
    res = client.get("/api/v1/users/me", headers=_auth_header(expired_token))
    assert res.status_code == 401


def test_access_token_signed_with_wrong_secret_returns_401(client):
    reg = _register_user(client)
    me = client.get("/api/v1/users/me", headers=_auth_header(reg.json()["access_token"]))
    user_id = me.json()["id"]

    now = datetime.now(timezone.utc)
    forged_token = jwt.encode(
        {"sub": str(user_id), "iat": now, "exp": now + timedelta(minutes=15), "type": "access"},
        "completely-different-secret-key-at-least-32-chars",
        algorithm=settings.JWT_ALGORITHM,
    )
    res = client.get("/api/v1/users/me", headers=_auth_header(forged_token))
    assert res.status_code == 401


def test_refresh_token_and_wrong_type_claim_rejected_as_access_token(client):
    reg = _register_user(client)
    raw_refresh = reg.cookies.get(REFRESH_COOKIE_NAME)
    me = client.get("/api/v1/users/me", headers=_auth_header(reg.json()["access_token"]))
    user_id = me.json()["id"]

    # Opaque refresh token is not accepted as Bearer access token
    assert client.get("/api/v1/users/me", headers=_auth_header(raw_refresh)).status_code == 401

    now = datetime.now(timezone.utc)
    # JWT with type="refresh" is rejected
    refresh_type_jwt = jwt.encode(
        {"sub": str(user_id), "iat": now, "exp": now + timedelta(minutes=15), "type": "refresh"},
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )
    assert client.get("/api/v1/users/me", headers=_auth_header(refresh_type_jwt)).status_code == 401

    # JWT with missing "type" claim is rejected
    missing_type_jwt = jwt.encode(
        {"sub": str(user_id), "iat": now, "exp": now + timedelta(minutes=15)},
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )
    assert client.get("/api/v1/users/me", headers=_auth_header(missing_type_jwt)).status_code == 401


# ---------------------------------------------------------------------------
# Refresh rotation, grace expiry, and missing cookie
# ---------------------------------------------------------------------------


def test_refresh_rotation_works_and_old_cookie_fails_after_grace_window(client, db_session):
    reg = _register_user(client)
    old_cookie = reg.cookies.get(REFRESH_COOKIE_NAME)
    assert old_cookie

    # First refresh rotates the cookie
    client.cookies.clear()
    client.cookies.set(REFRESH_COOKIE_NAME, old_cookie, path=REFRESH_COOKIE_PATH)
    ref_1 = client.post("/api/v1/auth/refresh")
    assert ref_1.status_code == 200
    _assert_no_password_leak(ref_1.json())
    new_cookie = ref_1.cookies.get(REFRESH_COOKIE_NAME)
    assert new_cookie and new_cookie != old_cookie

    # New cookie works for a subsequent rotation
    client.cookies.clear()
    client.cookies.set(REFRESH_COOKIE_NAME, new_cookie, path=REFRESH_COOKIE_PATH)
    ref_2 = client.post("/api/v1/auth/refresh")
    assert ref_2.status_code == 200
    newest_cookie = ref_2.cookies.get(REFRESH_COOKIE_NAME)
    assert newest_cookie and newest_cookie != new_cookie

    # Backdate old_cookie's revoked_at past the grace window
    old_row = db_session.query(RefreshToken).filter(RefreshToken.token_hash == hash_token(old_cookie)).first()
    assert old_row is not None
    old_row.revoked_at = datetime.now(timezone.utc) - timedelta(seconds=settings.REFRESH_GRACE_SECONDS + 5)
    db_session.commit()

    # Replaying old_cookie after grace window fails with 401 and clears the cookie
    client.cookies.clear()
    client.cookies.set(REFRESH_COOKIE_NAME, old_cookie, path=REFRESH_COOKIE_PATH)
    replay = client.post("/api/v1/auth/refresh")
    assert replay.status_code == 401
    _assert_refresh_cookie_cleared(replay)

    # Family revocation: newest_cookie is now invalid too
    client.cookies.clear()
    client.cookies.set(REFRESH_COOKIE_NAME, newest_cookie, path=REFRESH_COOKIE_PATH)
    after_reuse = client.post("/api/v1/auth/refresh")
    assert after_reuse.status_code == 401
    _assert_refresh_cookie_cleared(after_reuse)


def test_refresh_missing_cookie_returns_401_and_clears_cookie(client):
    client.cookies.clear()
    res = client.post("/api/v1/auth/refresh")
    assert res.status_code == 401
    _assert_refresh_cookie_cleared(res)


# ---------------------------------------------------------------------------
# Logout
# ---------------------------------------------------------------------------


def test_logout_is_idempotent_204_and_invalidates_refresh(client):
    reg = _register_user(client)
    cookie = reg.cookies.get(REFRESH_COOKIE_NAME)
    assert cookie

    # First logout with valid cookie returns 204 and clears cookie
    client.cookies.clear()
    client.cookies.set(REFRESH_COOKIE_NAME, cookie, path=REFRESH_COOKIE_PATH)
    out_1 = client.post("/api/v1/auth/logout")
    assert out_1.status_code == 204
    _assert_refresh_cookie_cleared(out_1)

    # Repeating logout with the same cookie is still 204
    client.cookies.clear()
    client.cookies.set(REFRESH_COOKIE_NAME, cookie, path=REFRESH_COOKIE_PATH)
    out_2 = client.post("/api/v1/auth/logout")
    assert out_2.status_code == 204

    # Logout without any cookie is still 204
    client.cookies.clear()
    out_3 = client.post("/api/v1/auth/logout")
    assert out_3.status_code == 204

    # Refresh with logged-out cookie fails with 401 and clears cookie
    client.cookies.clear()
    client.cookies.set(REFRESH_COOKIE_NAME, cookie, path=REFRESH_COOKIE_PATH)
    ref_after = client.post("/api/v1/auth/refresh")
    assert ref_after.status_code == 401
    _assert_refresh_cookie_cleared(ref_after)


# ---------------------------------------------------------------------------
# /users/me lifecycle (GET, PATCH, DELETE cascade)
# ---------------------------------------------------------------------------


def test_users_me_get_patch_delete_and_cascade_cleanup(client, db_session, monkeypatch):
    from app.services.gemini_service import gemini_service

    monkeypatch.setattr(gemini_service, "generate_reflection", lambda **kwargs: "Gentle mock reflection.")

    reg = _register_user(client, email="delete-me@example.com", full_name="Before Name")
    assert reg.status_code == 201
    access_token = reg.json()["access_token"]
    refresh_cookie = reg.cookies.get(REFRESH_COOKIE_NAME)
    headers = _auth_header(access_token)

    # GET /users/me
    me = client.get("/api/v1/users/me", headers=headers)
    assert me.status_code == 200
    user_id = me.json()["id"]
    assert me.json()["email"] == "delete-me@example.com"
    assert me.json()["full_name"] == "Before Name"
    _assert_no_password_leak(me.json())

    # PATCH /users/me
    patched = client.patch("/api/v1/users/me", headers=headers, json={"full_name": "After Name"})
    assert patched.status_code == 200
    assert patched.json()["full_name"] == "After Name"
    _assert_no_password_leak(patched.json())

    # Seed user-owned data across every resource
    session_res = client.post("/api/v1/chat/sessions", headers=headers, json={"title": "Alice Session"})
    assert session_res.status_code == 201
    session_id = session_res.json()["id"]
    msg_res = client.post(
        f"/api/v1/chat/sessions/{session_id}/messages",
        headers=headers,
        json={"content": "I am feeling a little tired today."},
    )
    assert msg_res.status_code == 200

    assert client.post("/api/v1/mood/entries", headers=headers, json={"mood_score": 4, "energy_level": 3}).status_code == 201
    assert (
        client.post(
            "/api/v1/journal/entries",
            headers=headers,
            json={"title": "Private note", "content": "Confidential reflection"},
        ).status_code
        == 201
    )
    assert client.post("/api/v1/checkin/today", headers=headers, json={"mood_score": 4, "notes": "Today"}).status_code == 201

    # Wrong password on DELETE is rejected and nothing is deleted
    bad_del = client.request(
        "DELETE",
        "/api/v1/users/me",
        headers=headers,
        json={"password": "IncorrectPassword!"},
    )
    assert bad_del.status_code == 400
    assert db_session.query(User).filter(User.id == user_id).first() is not None
    assert db_session.query(ChatSession).filter(ChatSession.user_id == user_id).count() == 1
    assert db_session.query(JournalEntry).filter(JournalEntry.user_id == user_id).count() == 1

    # Correct password deletes the account and clears the refresh cookie
    ok_del = client.request(
        "DELETE",
        "/api/v1/users/me",
        headers=headers,
        json={"password": PASSWORD},
    )
    assert ok_del.status_code == 200
    _assert_refresh_cookie_cleared(ok_del)

    # Access token and refresh cookie no longer work
    assert client.get("/api/v1/users/me", headers=headers).status_code == 401
    client.cookies.clear()
    client.cookies.set(REFRESH_COOKIE_NAME, refresh_cookie, path=REFRESH_COOKIE_PATH)
    assert client.post("/api/v1/auth/refresh").status_code == 401

    # User and all associated data are gone
    assert db_session.query(User).filter(User.id == user_id).first() is None
    assert db_session.query(RefreshToken).filter(RefreshToken.user_id == user_id).count() == 0
    assert db_session.query(ChatSession).filter(ChatSession.user_id == user_id).count() == 0
    assert db_session.query(ChatMessage).filter(ChatMessage.session_id == session_id).count() == 0
    assert db_session.query(MoodEntry).filter(MoodEntry.user_id == user_id).count() == 0
    assert db_session.query(JournalEntry).filter(JournalEntry.user_id == user_id).count() == 0
    assert db_session.query(DailyCheckIn).filter(DailyCheckIn.user_id == user_id).count() == 0

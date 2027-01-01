from app.core.config import settings
from app.core.cookies import REFRESH_COOKIE_NAME


def test_register_login_refresh_grace_and_logout_smoke(client):
    # Register sets refresh cookie and returns short-lived access token
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "smoke@example.com", "password": "StrongPassword123!", "full_name": "Smoke User"},
    )
    assert reg.status_code == 201
    reg_body = reg.json()
    assert reg_body["token_type"] == "bearer"
    assert reg_body["expires_in"] == settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    assert REFRESH_COOKIE_NAME in reg.cookies

    # Login returns identical 401 message for unknown email and wrong password
    bad_email = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@example.com", "password": "WrongPassword123!"},
    )
    bad_pass = client.post(
        "/api/v1/auth/login",
        json={"email": "smoke@example.com", "password": "WrongPassword123!"},
    )
    assert bad_email.status_code == 401
    assert bad_pass.status_code == 401
    assert bad_email.json()["detail"] == bad_pass.json()["detail"]

    # Login succeeds and sets cookie
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "smoke@example.com", "password": "StrongPassword123!"},
    )
    assert login.status_code == 200
    old_cookie = login.cookies.get(REFRESH_COOKIE_NAME)
    assert old_cookie

    # Refresh rotates and sends a new Set-Cookie header
    client.cookies.set(REFRESH_COOKIE_NAME, old_cookie)
    ref_1 = client.post("/api/v1/auth/refresh")
    assert ref_1.status_code == 200
    assert "set-cookie" in {k.lower() for k in ref_1.headers.keys()}
    assert ref_1.json()["expires_in"] == settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60

    # Replaying old cookie inside grace window succeeds WITHOUT sending Set-Cookie
    client.cookies.set(REFRESH_COOKIE_NAME, old_cookie)
    ref_grace = client.post("/api/v1/auth/refresh")
    assert ref_grace.status_code == 200
    assert "set-cookie" not in {k.lower() for k in ref_grace.headers.keys()}

    # Logout is idempotent (with cookie and without cookie both return 204)
    client.cookies.clear()
    out_1 = client.post("/api/v1/auth/logout")
    assert out_1.status_code == 204
    client.cookies.set(REFRESH_COOKIE_NAME, "nonexistent-token")
    out_2 = client.post("/api/v1/auth/logout")
    assert out_2.status_code == 204


def test_users_me_get_patch_delete_smoke(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "me@example.com", "password": "StrongPassword123!", "full_name": "Initial Name"},
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    # Old /auth/me and /auth/account routes are removed
    assert client.get("/api/v1/auth/me", headers=headers).status_code == 404
    assert client.request("DELETE", "/api/v1/auth/account", headers=headers, json={"password": "StrongPassword123!"}).status_code == 404

    # GET /users/me
    me = client.get("/api/v1/users/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["full_name"] == "Initial Name"

    # PATCH /users/me
    patched = client.patch("/api/v1/users/me", headers=headers, json={"full_name": "Updated Name"})
    assert patched.status_code == 200
    assert patched.json()["full_name"] == "Updated Name"

    # DELETE /users/me rejects wrong password
    wrong_del = client.request(
        "DELETE",
        "/api/v1/users/me",
        headers=headers,
        json={"password": "WrongPassword!"},
    )
    assert wrong_del.status_code == 400

    # DELETE /users/me succeeds with current password and clears cookie
    ok_del = client.request(
        "DELETE",
        "/api/v1/users/me",
        headers=headers,
        json={"password": "StrongPassword123!"},
    )
    assert ok_del.status_code == 200
    assert "set-cookie" in {k.lower() for k in ok_del.headers.keys()}
    assert client.get("/api/v1/users/me", headers=headers).status_code == 401

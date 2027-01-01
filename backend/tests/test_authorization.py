import pytest

from app.services.gemini_service import gemini_service

PASSWORD = "StrongPassword123!"


def _register_and_get_headers(client, email: str, full_name: str) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": PASSWORD, "full_name": full_name},
    )
    assert res.status_code == 201
    client.cookies.clear()
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


@pytest.fixture()
def user_pair(client):
    headers_a = _register_and_get_headers(client, "user-a@example.com", "User A")
    headers_b = _register_and_get_headers(client, "user-b@example.com", "User B")
    return headers_a, headers_b


# ---------------------------------------------------------------------------
# Unauthenticated requests return 401 across all user-owned endpoints
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "method,path,json_body",
    [
        # Users
        ("GET", "/api/v1/users/me", None),
        ("PATCH", "/api/v1/users/me", {"full_name": "Nope"}),
        ("DELETE", "/api/v1/users/me", {"password": PASSWORD}),
        # Auth-protected utilities
        ("GET", "/api/v1/auth/export", None),
        ("POST", "/api/v1/auth/change-password", {"current_password": PASSWORD, "new_password": "NewPassword123!"}),
        # Chat
        ("POST", "/api/v1/chat/sessions", {"title": "Unauth"}),
        ("GET", "/api/v1/chat/sessions", None),
        ("GET", "/api/v1/chat/sessions/1", None),
        ("PATCH", "/api/v1/chat/sessions/1", {"title": "Hacked"}),
        ("DELETE", "/api/v1/chat/sessions/1", None),
        ("POST", "/api/v1/chat/sessions/1/messages", {"content": "Hello"}),
        # Mood
        ("POST", "/api/v1/mood/entries", {"mood_score": 3, "energy_level": 3}),
        ("GET", "/api/v1/mood/history", None),
        ("GET", "/api/v1/mood/stats", None),
        # Journal
        ("POST", "/api/v1/journal/entries", {"title": "T", "content": "C"}),
        ("GET", "/api/v1/journal/entries", None),
        ("GET", "/api/v1/journal/entries/1", None),
        ("PUT", "/api/v1/journal/entries/1", {"title": "Updated"}),
        ("DELETE", "/api/v1/journal/entries/1", None),
        # Check-in
        ("POST", "/api/v1/checkin/today", {"mood_score": 3}),
        ("GET", "/api/v1/checkin/today", None),
        ("GET", "/api/v1/checkin/history", None),
    ],
)
def test_user_owned_endpoints_require_auth(client, method, path, json_body):
    client.cookies.clear()
    res = client.request(method, path, json=json_body)
    assert res.status_code == 401


# ---------------------------------------------------------------------------
# Chat cross-user authorization (user A vs user B)
# ---------------------------------------------------------------------------


def test_chat_cross_user_isolation(client, user_pair, monkeypatch):
    headers_a, headers_b = user_pair
    monkeypatch.setattr(gemini_service, "generate_reflection", lambda **kwargs: "Safe mocked reflection.")

    # User A and User B each create a chat session
    sess_a = client.post("/api/v1/chat/sessions", headers=headers_a, json={"title": "Alice Private Chat"})
    assert sess_a.status_code == 201
    id_a = sess_a.json()["id"]

    sess_b = client.post("/api/v1/chat/sessions", headers=headers_b, json={"title": "Bob Private Chat"})
    assert sess_b.status_code == 201
    id_b = sess_b.json()["id"]

    # User B adds a message to their own session
    msg_b = client.post(
        f"/api/v1/chat/sessions/{id_b}/messages",
        headers=headers_b,
        json={"content": "Bob's private reflection"},
    )
    assert msg_b.status_code == 200
    original_msg_count = len(client.get(f"/api/v1/chat/sessions/{id_b}", headers=headers_b).json()["messages"])

    # A's list never contains B's session
    list_a = client.get("/api/v1/chat/sessions", headers=headers_a)
    assert list_a.status_code == 200
    ids_a = [s["id"] for s in list_a.json()]
    assert id_a in ids_a
    assert id_b not in ids_a

    # A cannot get, patch, delete, or send messages to B's session
    assert client.get(f"/api/v1/chat/sessions/{id_b}", headers=headers_a).status_code == 404
    assert (
        client.patch(f"/api/v1/chat/sessions/{id_b}", headers=headers_a, json={"title": "Overwritten by A"}).status_code
        == 404
    )
    assert client.delete(f"/api/v1/chat/sessions/{id_b}", headers=headers_a).status_code == 404
    assert (
        client.post(
            f"/api/v1/chat/sessions/{id_b}/messages",
            headers=headers_a,
            json={"content": "Injected by A"},
        ).status_code
        == 404
    )

    # B's session is completely unchanged
    b_after = client.get(f"/api/v1/chat/sessions/{id_b}", headers=headers_b)
    assert b_after.status_code == 200
    assert b_after.json()["title"] == "Bob Private Chat"
    assert len(b_after.json()["messages"]) == original_msg_count


# ---------------------------------------------------------------------------
# Journal cross-user authorization (user A vs user B)
# ---------------------------------------------------------------------------


def test_journal_cross_user_isolation(client, user_pair):
    headers_a, headers_b = user_pair

    entry_a = client.post(
        "/api/v1/journal/entries",
        headers=headers_a,
        json={"title": "Alice Journal", "content": "Alice secret thoughts", "mood_tag": "calm"},
    )
    assert entry_a.status_code == 201
    id_a = entry_a.json()["id"]

    entry_b = client.post(
        "/api/v1/journal/entries",
        headers=headers_b,
        json={"title": "Bob Journal", "content": "Bob secret thoughts", "mood_tag": "hopeful"},
    )
    assert entry_b.status_code == 201
    id_b = entry_b.json()["id"]

    # A's list never contains B's entry
    list_a = client.get("/api/v1/journal/entries", headers=headers_a)
    assert list_a.status_code == 200
    ids_a = [e["id"] for e in list_a.json()]
    assert id_a in ids_a
    assert id_b not in ids_a

    # A cannot get, update, or delete B's entry
    assert client.get(f"/api/v1/journal/entries/{id_b}", headers=headers_a).status_code == 404
    assert (
        client.put(
            f"/api/v1/journal/entries/{id_b}",
            headers=headers_a,
            json={"title": "Hijacked", "content": "Tampered"},
        ).status_code
        == 404
    )
    assert client.delete(f"/api/v1/journal/entries/{id_b}", headers=headers_a).status_code == 404

    # B's entry is completely unchanged
    b_after = client.get(f"/api/v1/journal/entries/{id_b}", headers=headers_b)
    assert b_after.status_code == 200
    assert b_after.json()["title"] == "Bob Journal"
    assert b_after.json()["content"] == "Bob secret thoughts"
    assert b_after.json()["mood_tag"] == "hopeful"


# ---------------------------------------------------------------------------
# Mood cross-user authorization (user A vs user B)
# ---------------------------------------------------------------------------


def test_mood_cross_user_isolation(client, user_pair):
    headers_a, headers_b = user_pair

    mood_a = client.post(
        "/api/v1/mood/entries",
        headers=headers_a,
        json={"mood_score": 5, "energy_level": 4, "notes": "Alice mood"},
    )
    assert mood_a.status_code == 201

    mood_b = client.post(
        "/api/v1/mood/entries",
        headers=headers_b,
        json={"mood_score": 1, "energy_level": 1, "notes": "Bob mood"},
    )
    assert mood_b.status_code == 201

    history_a = client.get("/api/v1/mood/history", headers=headers_a)
    assert history_a.status_code == 200
    notes_a = [m["notes"] for m in history_a.json()]
    assert notes_a == ["Alice mood"]

    stats_a = client.get("/api/v1/mood/stats", headers=headers_a)
    assert stats_a.status_code == 200
    assert stats_a.json()["total_entries"] == 1
    assert stats_a.json()["average_mood"] == 5.0
    assert stats_a.json()["average_energy"] == 4.0

    # B's mood data is untouched and isolated
    stats_b = client.get("/api/v1/mood/stats", headers=headers_b)
    assert stats_b.status_code == 200
    assert stats_b.json()["total_entries"] == 1
    assert stats_b.json()["average_mood"] == 1.0


# ---------------------------------------------------------------------------
# Check-in cross-user authorization (user A vs user B)
# ---------------------------------------------------------------------------


def test_checkin_cross_user_isolation(client, user_pair):
    headers_a, headers_b = user_pair

    b_create = client.post(
        "/api/v1/checkin/today",
        headers=headers_b,
        json={"mood_score": 2, "gratitude_note": "Bob gratitude", "notes": "Bob private checkin"},
    )
    assert b_create.status_code == 201
    b_id = b_create.json()["id"]

    # Before A checks in, A sees no check-in for today and empty history
    today_a_empty = client.get("/api/v1/checkin/today", headers=headers_a)
    assert today_a_empty.status_code == 200
    assert today_a_empty.json() is None

    history_a_empty = client.get("/api/v1/checkin/history", headers=headers_a)
    assert history_a_empty.status_code == 200
    assert history_a_empty.json() == []

    # A logs today's check-in; it must NOT overwrite B's check-in
    a_create = client.post(
        "/api/v1/checkin/today",
        headers=headers_a,
        json={"mood_score": 5, "gratitude_note": "Alice gratitude", "notes": "Alice private checkin"},
    )
    assert a_create.status_code == 201
    assert a_create.json()["id"] != b_id

    history_a = client.get("/api/v1/checkin/history", headers=headers_a)
    assert history_a.status_code == 200
    assert [c["notes"] for c in history_a.json()] == ["Alice private checkin"]

    # B's check-in is completely unchanged
    today_b = client.get("/api/v1/checkin/today", headers=headers_b)
    assert today_b.status_code == 200
    assert today_b.json()["id"] == b_id
    assert today_b.json()["mood_score"] == 2
    assert today_b.json()["notes"] == "Bob private checkin"

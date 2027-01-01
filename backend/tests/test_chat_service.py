from datetime import datetime, timedelta, timezone
import pytest
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.chat import ChatSession
from app.models.user import User
from app.services import chat_service
from app.services.chat_service import MAX_LIST_LIMIT, NotFoundError

PASSWORD = "StrongPassword123!"


def _make_user(db: Session, email: str) -> User:
    user = User(email=email, hashed_password=hash_password(PASSWORD), full_name="Tester", is_active=True)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def _register_headers(client, email: str) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": PASSWORD, "full_name": "Chat Tester"},
    )
    assert res.status_code == 201
    client.cookies.clear()
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_get_owned_session_returns_same_error_for_missing_and_other_user(db_session: Session):
    owner = _make_user(db_session, "owner@example.com")
    other = _make_user(db_session, "other@example.com")

    session = chat_service.create_session(db_session, owner.id, "Owner Session")

    # Owner gets the session
    found = chat_service.get_owned_session(db_session, owner.id, session.id)
    assert found.id == session.id

    # Missing ID and another user's session raise identical NotFoundError messages
    with pytest.raises(NotFoundError) as missing_exc:
        chat_service.get_owned_session(db_session, owner.id, 999999)

    with pytest.raises(NotFoundError) as other_exc:
        chat_service.get_owned_session(db_session, other.id, session.id)

    assert str(missing_exc.value) == str(other_exc.value)


def test_list_sessions_pagination_and_newest_first_order(client, db_session: Session):
    headers = _register_headers(client, "pager@example.com")
    user = db_session.query(User).filter(User.email == "pager@example.com").first()
    assert user is not None

    base_time = datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)
    for i in range(5):
        s = ChatSession(
            user_id=user.id,
            title=f"Session {i}",
            created_at=base_time + timedelta(minutes=i),
            updated_at=base_time + timedelta(minutes=i),
        )
        db_session.add(s)
    db_session.commit()

    # Default response returns newest-first (Session 4 down to Session 0)
    default_res = client.get("/api/v1/chat/sessions", headers=headers)
    assert default_res.status_code == 200
    assert [s["title"] for s in default_res.json()] == [
        "Session 4",
        "Session 3",
        "Session 2",
        "Session 1",
        "Session 0",
    ]

    # Paginated slices via limit & offset
    page_1 = client.get("/api/v1/chat/sessions?limit=2&offset=0", headers=headers)
    assert page_1.status_code == 200
    assert [s["title"] for s in page_1.json()] == ["Session 4", "Session 3"]

    page_2 = client.get("/api/v1/chat/sessions?limit=2&offset=2", headers=headers)
    assert page_2.status_code == 200
    assert [s["title"] for s in page_2.json()] == ["Session 2", "Session 1"]

    page_3 = client.get("/api/v1/chat/sessions?limit=2&offset=4", headers=headers)
    assert page_3.status_code == 200
    assert [s["title"] for s in page_3.json()] == ["Session 0"]

    # Out-of-bounds pagination params rejected by FastAPI validation
    assert client.get(f"/api/v1/chat/sessions?limit={MAX_LIST_LIMIT + 1}", headers=headers).status_code == 422
    assert client.get("/api/v1/chat/sessions?limit=0", headers=headers).status_code == 422
    assert client.get("/api/v1/chat/sessions?offset=-1", headers=headers).status_code == 422

    # Service enforces MAX_LIST_LIMIT even when called directly
    direct = chat_service.list_sessions(db_session, user.id, limit=500, offset=-5)
    assert len(direct) == 5

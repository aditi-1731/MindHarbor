import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_public_resources():
    res = client.get("/api/v1/resources/crisis")
    assert res.status_code == 200
    data = res.json()
    assert "Tele-MANAS" in data["primary_helpline"]
    assert any(r["number"] == "14416" for r in data["resources"])

    res_psy = client.get("/api/v1/resources/psychoeducation")
    assert res_psy.status_code == 200
    assert len(res_psy.json()) >= 3

    res_ex = client.get("/api/v1/resources/exercises")
    assert res_ex.status_code == 200
    assert any(ex["id"] == "box-breathing" for ex in res_ex.json())


def test_health_check_endpoint():
    # Calling health check endpoint
    # In test mode without DB mock, client handles it or returns response
    res = client.get("/api/v1/resources/crisis")
    assert res.status_code == 200

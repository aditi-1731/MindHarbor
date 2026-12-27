def test_public_resources(client):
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


def test_health_check_endpoint(client):
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert data["app"] == "MindHarbor"
    assert data["database"] == "connected"
    assert "not a clinical service" in data["disclaimer"].lower()

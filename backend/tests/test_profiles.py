def test_create_profile(client, seed_catalog):
    r = client.post("/api/v1/profiles", json={"skills": [{"skill_id": 7, "level": 2}]})
    assert r.status_code == 201


def test_level_4_returns_422(client, seed_catalog):
    r = client.post("/api/v1/profiles", json={"skills": [{"skill_id": 7, "level": 4}]})
    assert r.status_code == 422


def test_unknown_skill_returns_404(client, seed_catalog):
    r = client.post("/api/v1/profiles", json={"skills": [{"skill_id": 999, "level": 1}]})
    assert r.status_code == 404
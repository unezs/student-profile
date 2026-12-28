from app.models import Prerequisite


def _create_profile(client, skills):
    r = client.post("/api/v1/profiles", json={"skills": skills})
    assert r.status_code == 201
    return r.json()["id"]


def test_direct_gaps(client, seed_catalog):
    """Прямой пробел: Django (3) required 2, у студента 0 => direct."""
    pid = _create_profile(client, [])
    r = client.post("/api/v1/routes", json={"profile_id": pid, "specialty_id": 1})
    assert r.status_code == 200
    gaps = r.json()["gaps"]
    django = [g for g in gaps if g["skill_id"] == 3]
    assert len(django) == 1
    assert django[0]["reason"] == "direct"
    assert django[0]["current_level"] == 0
    assert django[0]["required_level"] == 2


def test_transitive_prerequisites(client, seed_catalog):
    """Цепочка Python => ООП => Django; требование только к Django.
    Python и ООП должны попасть в пробелы как prerequisite."""
    pid = _create_profile(client, [])
    r = client.post("/api/v1/routes", json={"profile_id": pid, "specialty_id": 1})
    assert r.status_code == 200
    gaps = r.json()["gaps"]
    by_skill = {g["skill_id"]: g for g in gaps}

    assert 3 in by_skill and by_skill[3]["reason"] == "direct"
    assert 2 in by_skill and by_skill[2]["reason"] == "prerequisite"
    assert 1 in by_skill and by_skill[1]["reason"] == "prerequisite"


def test_known_prerequisite_not_repeated(client, seed_catalog):
    """Если Python уже освоен (level 2), он не попадает в пробелы,
    но ООП (0) и Django (0) - попадают."""
    pid = _create_profile(client, [{"skill_id": 1, "level": 2}])
    r = client.post("/api/v1/routes", json={"profile_id": pid, "specialty_id": 1})
    assert r.status_code == 200
    gaps = r.json()["gaps"]
    ids = {g["skill_id"] for g in gaps}
    assert 1 not in ids          # Python не в пробелах
    assert 2 in ids              # ООП - prerequisite
    assert 3 in ids              # Django - direct


def test_order_prerequisite_before_dependent(client, seed_catalog):
    """Порядок: Python → ООП → Django."""
    pid = _create_profile(client, [])
    r = client.post("/api/v1/routes", json={"profile_id": pid, "specialty_id": 1})
    assert r.status_code == 200
    steps = r.json()["steps"]
    order_by_skill = {s["skill_id"]: s["order"] for s in steps}
    assert order_by_skill[1] < order_by_skill[2] < order_by_skill[3]


def test_stable_order(client, seed_catalog):
    """Повторный расчёт даёт тот же порядок."""
    pid = _create_profile(client, [])
    r1 = client.post("/api/v1/routes", json={"profile_id": pid, "specialty_id": 1})
    r2 = client.post("/api/v1/routes", json={"profile_id": pid, "specialty_id": 1})
    assert r1.status_code == 200 and r2.status_code == 200
    assert [s["skill_id"] for s in r1.json()["steps"]] == \
           [s["skill_id"] for s in r2.json()["steps"]]


def test_empty_gaps(client, seed_catalog):
    """Все требования выполнены → gaps=[], steps=[], estimated_hours=0."""
    pid = _create_profile(client, [{"skill_id": 3, "level": 3}])
    # Но Django зависит от ООП и Python — если они 0, они станут prerequisite.
    # Чтобы gaps был пуст, нужно, чтобы и предпосылки были освоены.
    # В этом тесте проверяем, что при пустом gaps (если все навыки есть) шагов 0.
    # Поэтому создадим профиль, где все три навыка на уровне 3.
    pid2 = _create_profile(client, [
        {"skill_id": 1, "level": 3},
        {"skill_id": 2, "level": 3},
        {"skill_id": 3, "level": 3},
    ])
    r = client.post("/api/v1/routes", json={"profile_id": pid2, "specialty_id": 1})
    assert r.status_code == 200
    body = r.json()
    assert body["gaps"] == []
    assert body["steps"] == []
    assert body["estimated_hours"] == 0.0


def test_cycle_returns_409(client, seed_catalog, db):
    """Цикл Python => ООП => Django => Python => 409 GRAPH_CYCLE."""
    # добавить обратную связь Django => Python
    db.add(Prerequisite(source_skill_id=3, target_skill_id=1, type="prerequisite"))
    db.commit()

    pid = _create_profile(client, [])
    r = client.post("/api/v1/routes", json={"profile_id": pid, "specialty_id": 1})
    assert r.status_code == 409
    detail = r.json()["detail"]
    assert detail["error"]["code"] == "GRAPH_CYCLE"
    assert "cycle" in detail["error"]["details"]


def test_profile_not_found(client, seed_catalog):
    r = client.post("/api/v1/routes", json={"profile_id": 999, "specialty_id": 1})
    assert r.status_code == 404


def test_specialty_not_found(client, seed_catalog):
    pid = _create_profile(client, [])
    r = client.post("/api/v1/routes", json={"profile_id": pid, "specialty_id": 999})
    assert r.status_code == 404

def test_transferred_skills(client, seed_catalog):
    """Навык, освоенный на уровне >= required, попадает в transferred."""
    # seed_catalog: требование Django(3) required 2
    pid = _create_profile(client, [{"skill_id": 3, "level": 2}])
    r = client.post("/api/v1/routes", json={"profile_id": pid, "specialty_id": 1})
    assert r.status_code == 200
    body = r.json()
    transferred = body["transferred"]
    assert any(t["skill_id"] == 3 for t in transferred)
    # Django не в gaps
    assert all(g["skill_id"] != 3 for g in body["gaps"])


def test_materials_filled_in_steps(client, seed_catalog, db):
    """Если для навыка есть материал, material_ids не пуст."""
    # добавить материал для Django(3)
    from app.models import Material, MaterialSkill
    db.add(Material(id=1, title="Django Docs", url="https://docs.djangoproject.com/",
                    type="курс", language="en", estimated_hours=8, checked_at="2026-12-01"))
    db.add(MaterialSkill(material_id=1, skill_id=3))
    db.commit()

    pid = _create_profile(client, [])
    r = client.post("/api/v1/routes", json={"profile_id": pid, "specialty_id": 1})
    assert r.status_code == 200
    steps = r.json()["steps"]
    django_step = [s for s in steps if s["skill_id"] == 3]
    assert django_step and django_step[0]["material_ids"] == [1]
    assert r.json()["estimated_hours"] > 0


def test_materials_endpoint(client, seed_catalog, db):
    """GET /materials?skill_id=3 возвращает материал."""
    from app.models import Material, MaterialSkill
    db.add(Material(id=1, title="Django Docs", url="https://docs.djangoproject.com/",
                    type="курс", language="en", estimated_hours=8, checked_at="2026-12-01"))
    db.add(MaterialSkill(material_id=1, skill_id=3))
    db.commit()

    r = client.get("/api/v1/materials?skill_id=3")
    assert r.status_code == 200
    items = r.json()["items"]
    assert len(items) == 1
    assert items[0]["title"] == "Django Docs"

def test_transferred_skills(client, seed_catalog):
    """Навык, освоенный на уровне >= required, попадает в transferred."""
    pid = _create_profile(client, [{"skill_id": 3, "level": 2}])
    r = client.post("/api/v1/routes", json={"profile_id": pid, "specialty_id": 1})
    assert r.status_code == 200
    body = r.json()
    assert any(t["skill_id"] == 3 for t in body["transferred"])
    assert all(g["skill_id"] != 3 for g in body["gaps"])


def test_materials_filled_in_steps(client, seed_catalog, db):
    """Если для навыка есть материал, material_ids не пуст, estimated_hours > 0."""
    from app.models import Material, MaterialSkill
    db.add(Material(
        id=1, title="Django Docs", url="https://docs.djangoproject.com/",
        type="курс", language="en", estimated_hours=8, checked_at="2026-12-01"
    ))
    db.add(MaterialSkill(material_id=1, skill_id=3))
    db.commit()

    pid = _create_profile(client, [])
    r = client.post("/api/v1/routes", json={"profile_id": pid, "specialty_id": 1})
    assert r.status_code == 200
    body = r.json()
    steps = body["steps"]
    django_step = [s for s in steps if s["skill_id"] == 3]
    assert django_step and django_step[0]["material_ids"] == [1]
    assert body["estimated_hours"] > 0


def test_materials_endpoint(client, seed_catalog, db):
    """GET /materials?skill_id=3 возвращает материал."""
    from app.models import Material, MaterialSkill
    db.add(Material(
        id=1, title="Django Docs", url="https://docs.djangoproject.com/",
        type="курс", language="en", estimated_hours=8, checked_at="2026-12-01"
    ))
    db.add(MaterialSkill(material_id=1, skill_id=3))
    db.commit()

    r = client.get("/api/v1/materials?skill_id=3")
    assert r.status_code == 200
    items = r.json()["items"]
    assert len(items) == 1
    assert items[0]["title"] == "Django Docs"
    assert items[0]["skill_ids"] == [3]
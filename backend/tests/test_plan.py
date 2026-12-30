from app.routers.jobs import match


def test_known_child_still_requires_parents(client, seed_catalog):
    profile = client.post("/api/v1/profiles", json={"skills": [{"skill_id": 3, "level": 2}]}).json()
    body = {"profile_id": profile["id"], "specialty_id": 1}
    plan = client.post("/api/v1/plan", json=body).json()
    assert [s["id"] for s in plan["steps"]] == [1, 2]
    assert all(s["base"] for s in plan["steps"])
    route = client.post("/api/v1/routes", json=body).json()
    assert [s["skill_id"] for s in route["steps"]] == [1, 2]
    focused = client.post("/api/v1/plan", json={**body, "focus": [4]}).json()
    assert focused["target"] == {"4": 1}


def test_invalid_profile(client, seed_catalog):
    skill = {"skill_id": 1, "level": 2}
    for values in [[skill, skill], [{**skill, "level": 1.5}], [{**skill, "level": True}]]:
        assert client.post("/api/v1/profiles", json={"skills": values}).status_code == 422


def test_terms_are_distinct():
    rows = [{"title": "Frontend Developer", "text": "JavaScript and React", "company": "Demo"}]
    jobs = match([(rows, False)], [(1, "Java"), (2, "JavaScript"), (3, "React")])
    assert jobs["items"][0]["skills"] == [2, 3]


def test_country_precedence_and_remote():
    from app.services.locations import countries
    assert countries("Москва, Санкт-Петербург") == ["Россия"]
    assert countries("London; Remote, Germany") == ["Великобритания", "Германия"]
    assert countries("Remote") == []
    rows = [dict(title="Python developer", company="Team", text="SQL", location=location)
            for location in ("Berlin", "Москва", "Удалённо")]
    result = match([(rows, False)], [(1, "Python"), (2, "SQL")])["items"]
    assert [item["countries"] for item in result] == [["Россия"], ["Германия"], []]


def test_rss_location():
    from app.services.russian_jobs import parse_habr
    xml = """<rss><channel><item><title>Требуется «QA»</title>
    <link>https://career.habr.com/vacancies/12345</link>
    <description>Вакансия «QA». Томск (Россия). Требуемые навыки: #Python</description>
    </item></channel></rss>"""
    job, = parse_habr(xml)
    assert job["countries"] == ["Россия"]
    assert job["title"] == "QA"

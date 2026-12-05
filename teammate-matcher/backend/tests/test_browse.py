P1 = "00000201-0000-4000-8000-000000000201"
P14 = "00000214-0000-4000-8000-000000000214"
P15 = "00000215-0000-4000-8000-000000000215"


def _python_skill_id(client, headers):
    response = client.get("/api/skills", headers=headers, params={"q": "Python"})
    assert response.status_code == 200
    return next(skill["id"] for skill in response.json() if skill["name"] == "Python")


def test_browse_requires_auth(seeded):
    assert seeded.get("/api/projects").status_code == 401


def test_browse_excludes_closed_projects(seeded, login_as):
    headers, _ = login_as("demo@otc.dev")
    response = seeded.get("/api/projects", headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert body
    assert all(project["status"] != "closed" for project in body)
    ids = {project["id"] for project in body}
    assert P1 in ids
    assert P15 not in ids


def test_browse_text_and_type_filters(seeded, login_as):
    headers, _ = login_as("demo@otc.dev")

    text = seeded.get("/api/projects", headers=headers, params={"q": "ride"}).json()
    assert [project["title"] for project in text] == ["Campus Ride Share"]

    hackathons = seeded.get(
        "/api/projects", headers=headers, params={"type": "hackathon"}
    ).json()
    assert hackathons
    assert all(project["type"] == "hackathon" for project in hackathons)

    invalid = seeded.get("/api/projects", headers=headers, params={"type": "party"})
    assert invalid.status_code == 422


def test_browse_skills_filter_uses_open_slots(seeded, login_as):
    headers, _ = login_as("demo@otc.dev")
    python_id = _python_skill_id(seeded, headers)

    response = seeded.get("/api/projects", headers=headers, params={"skills": python_id})
    assert response.status_code == 200
    projects = response.json()
    assert projects
    ids = {project["id"] for project in projects}
    assert P1 in ids

    # Every returned project must have an open slot that requires Python.
    for project in projects:
        detail = seeded.get(f"/api/projects/{project['id']}", headers=headers).json()
        open_skills = {
            skill["name"]
            for slot in detail["role_slots"]
            if slot["status"] == "open"
            for skill in slot["skills"]
        }
        assert "Python" in open_skills

    invalid = seeded.get("/api/projects", headers=headers, params={"skills": "not-a-uuid"})
    assert invalid.status_code == 422


def test_browse_hours_buckets(seeded, login_as):
    headers, _ = login_as("demo@otc.dev")

    short = seeded.get("/api/projects", headers=headers, params={"hours": "0-5"}).json()
    short_ids = {project["id"] for project in short}
    assert short
    assert P1 not in short_ids
    for project in short:
        detail = seeded.get(f"/api/projects/{project['id']}", headers=headers).json()
        assert any(
            slot["status"] == "open" and 0 <= slot["hrs_per_week"] <= 5
            for slot in detail["role_slots"]
        )

    long = seeded.get("/api/projects", headers=headers, params={"hours": "20+"}).json()
    assert long == []

    invalid = seeded.get("/api/projects", headers=headers, params={"hours": "30-40"})
    assert invalid.status_code == 422

    limited = seeded.get("/api/projects", headers=headers, params={"limit": 1}).json()
    assert len(limited) == 1


def test_browse_cards_include_best_match(seeded, login_as):
    headers, _ = login_as("demo@otc.dev")
    cards = seeded.get("/api/projects", headers=headers).json()
    for card in cards:
        if card["open_role_count"] > 0:
            assert card["best_match"] is not None
            assert 0 <= card["best_match"]["score"] <= 100
        else:
            assert card["best_match"] is None

    # Lina has Figma + UI/UX Design, 12h/wk, and startup motivation.
    lina_headers, _ = login_as("lina@otc.dev")
    p1_card = next(
        card
        for card in seeded.get("/api/projects", headers=lina_headers).json()
        if card["id"] == P1
    )
    assert p1_card["best_match"]["role_title"] == "UI/UX Designer"
    assert p1_card["best_match"]["score"] == 100


def test_project_detail_gap_analysis_and_owner_view(seeded, login_as):
    demo_headers, _ = login_as("demo@otc.dev")
    detail = seeded.get(f"/api/projects/{P1}", headers=demo_headers)
    assert detail.status_code == 200
    body = detail.json()
    assert body["is_owner"] is False
    assert set(body["missing_categories"]) == {"backend", "ui_ux_design", "mobile"}
    assert {"Figma", "UI/UX Design", "Flutter"}.issubset(set(body["missing_skills"]))
    assert all(
        slot["my_match"] is not None
        for slot in body["role_slots"]
        if slot["status"] == "open"
    )

    owner_headers, _ = login_as("lead@otc.dev")
    owner_view = seeded.get(f"/api/projects/{P1}", headers=owner_headers).json()
    assert owner_view["is_owner"] is True
    assert all(slot["my_match"] is None for slot in owner_view["role_slots"])
    assert any(member["name"] == "Aisha Rahman" for member in owner_view["members"])

    # A full project's filled slots never expose a match.
    full = seeded.get(f"/api/projects/{P14}", headers=demo_headers).json()
    assert full["status"] == "full"
    assert all(slot["my_match"] is None for slot in full["role_slots"])


def test_role_match_endpoint(seeded, login_as):
    demo_headers, _ = login_as("demo@otc.dev")
    p1 = seeded.get(f"/api/projects/{P1}", headers=demo_headers).json()
    open_slot = next(slot for slot in p1["role_slots"] if slot["status"] == "open")

    response = seeded.get(f"/api/roles/{open_slot['id']}/match", headers=demo_headers)
    assert response.status_code == 200
    assert "explanation" in response.json()

    owner_headers, _ = login_as("lead@otc.dev")
    assert seeded.get(f"/api/roles/{open_slot['id']}/match", headers=owner_headers).status_code == 409

    full = seeded.get(f"/api/projects/{P14}", headers=demo_headers).json()
    filled_slot = next(slot for slot in full["role_slots"] if slot["status"] == "filled")
    assert seeded.get(f"/api/roles/{filled_slot['id']}/match", headers=demo_headers).status_code == 409
    assert seeded.get("/api/roles/not-a-uuid/match", headers=demo_headers).status_code == 422

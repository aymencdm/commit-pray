P1 = 201
P2 = 202
P10 = 210
P14 = 214
P15 = 215


def test_recommended_requires_auth(seeded):
    assert seeded.get("/api/matches/recommended").status_code == 401


def test_recommended_sorted_and_excludes_filled_and_closed(seeded, login_as):
    headers, _ = login_as("demo@otc.dev")
    response = seeded.get("/api/matches/recommended", headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert 0 < len(body) <= 10

    scores = [item["match"]["score"] for item in body]
    assert scores == sorted(scores, reverse=True)
    project_ids = {item["project_id"] for item in body}
    assert P14 not in project_ids  # slots are filled
    assert P15 not in project_ids  # project is closed


def test_recommended_excludes_own_projects_and_applied_slots(seeded, login_as):
    # Omar owns P2 and already applied to P1 slot 0 and P10 slot 1.
    headers, _ = login_as("omar@otc.dev")

    def applied_slot_ids(project_id):
        detail = seeded.get(f"/api/projects/{project_id}", headers=headers).json()
        return {
            slot["id"]
            for slot in detail["role_slots"]
            if slot["my_application_status"] is not None
        }

    recommended = seeded.get("/api/matches/recommended", headers=headers).json()
    recommended_slots = {item["role_slot_id"] for item in recommended}
    recommended_projects = {item["project_id"] for item in recommended}

    assert P2 not in recommended_projects
    assert not (applied_slot_ids(P1) & recommended_slots)  # applied to one P1 slot
    assert not (applied_slot_ids(P10) & recommended_slots)  # applied to one P10 slot


def test_recommended_excludes_lead_projects(seeded, login_as):
    headers, _ = login_as("lead@otc.dev")
    body = seeded.get("/api/matches/recommended", headers=headers).json()
    project_ids = {item["project_id"] for item in body}
    assert P1 not in project_ids
    assert 212 not in project_ids

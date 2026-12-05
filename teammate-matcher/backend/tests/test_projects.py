import pytest
from sqlalchemy import func, select

from app.models import Application, ProjectMember, RoleSlot


def _create_skill(client, headers, name):
    response = client.post("/api/skills", headers=headers, json={"name": name})
    assert response.status_code in (200, 201), response.text
    return response.json()["id"]


def _payload(skill_ids, *, max_members=4, title="Test Project"):
    return {
        "title": title,
        "description": "A project created by the test suite.",
        "type": "hackathon",
        "max_members": max_members,
        "role_slots": [
            {
                "title": "Backend Developer",
                "category": "backend",
                "skill_ids": [skill_ids[0]],
                "hrs_per_week": 10,
            },
            {
                "title": "Designer",
                "category": "ui_ux_design",
                "skill_ids": [skill_ids[1]],
                "hrs_per_week": 5,
            },
        ],
    }


@pytest.fixture()
def project(client, auth):
    headers, user, _ = auth
    skill_ids = [_create_skill(client, headers, "Python"), _create_skill(client, headers, "Figma")]
    response = client.post("/api/projects", headers=headers, json=_payload(skill_ids))
    assert response.status_code == 201, response.text
    return headers, user, response.json(), skill_ids


def test_create_project(client, auth):
    headers, user, _ = auth
    skill_ids = [_create_skill(client, headers, "Python"), _create_skill(client, headers, "Figma")]
    response = client.post("/api/projects", headers=headers, json=_payload(skill_ids))
    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Test Project"
    assert body["is_owner"] is True
    assert body["status"] == "active"
    assert body["member_count"] == 1
    assert body["members"][0]["user_id"] == user["id"]
    assert len(body["role_slots"]) == 2
    assert body["missing_categories"] == ["backend", "ui_ux_design"]
    assert set(body["missing_skills"]) == {"Python", "Figma"}
    assert body["role_slots"][0]["my_match"] is None


def test_create_project_requires_auth(client):
    response = client.post(
        "/api/projects",
        json={
            "title": "No Auth",
            "description": "x",
            "type": "hackathon",
            "max_members": 3,
            "role_slots": [
                {"title": "Dev", "category": "backend", "skill_ids": [], "hrs_per_week": 5}
            ],
        },
    )
    assert response.status_code == 401


def test_create_project_rejects_too_many_slots(client, auth):
    headers, _, _ = auth
    response = client.post(
        "/api/projects",
        headers=headers,
        json={
            "title": "Too Many",
            "description": "x",
            "type": "hackathon",
            "max_members": 2,
            "role_slots": [
                {"title": "A", "category": "backend", "skill_ids": [], "hrs_per_week": 5},
                {"title": "B", "category": "frontend", "skill_ids": [], "hrs_per_week": 5},
            ],
        },
    )
    assert response.status_code == 422


def test_create_project_rejects_unknown_skill(client, auth):
    headers, _, _ = auth
    payload = _payload([999999, 999998])
    response = client.post("/api/projects", headers=headers, json=payload)
    assert response.status_code == 404


def test_non_owner_cannot_update_or_delete_project(client, auth, signup):
    headers, user, _ = auth
    skill_ids = [_create_skill(client, headers, "Python"), _create_skill(client, headers, "Figma")]
    created = client.post("/api/projects", headers=headers, json=_payload(skill_ids)).json()

    other = signup()
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}

    update = client.put(
        f"/api/projects/{created['id']}", headers=other_headers, json={"title": "Hijacked"}
    )
    assert update.status_code == 403
    delete = client.delete(f"/api/projects/{created['id']}", headers=other_headers)
    assert delete.status_code == 403

    # Public project detail is readable by any authenticated student.
    detail = client.get(f"/api/projects/{created['id']}", headers=other_headers)
    assert detail.status_code == 200
    assert detail.json()["is_owner"] is False
    assert detail.json()["role_slots"][0]["my_match"]["score"] >= 0


def test_my_projects_lists_only_owned(client, project, signup):
    headers, _, body, _ = project
    response = client.get("/api/projects/mine", headers=headers)
    assert response.status_code == 200
    assert [project_card["id"] for project_card in response.json()] == [body["id"]]

    other = signup()
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}
    assert client.get("/api/projects/mine", headers=other_headers).json() == []


def test_owner_can_update_and_delete_project(client, project):
    headers, _, body, _ = project
    updated = client.put(
        f"/api/projects/{body['id']}",
        headers=headers,
        json={"title": "Renamed Project", "max_members": 5},
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Renamed Project"
    assert updated.json()["max_members"] == 5

    deleted = client.delete(f"/api/projects/{body['id']}", headers=headers)
    assert deleted.status_code == 204
    assert client.get(f"/api/projects/{body['id']}", headers=headers).status_code == 404


def test_update_max_members_below_slots_conflicts(client, project):
    headers, _, body, _ = project
    response = client.put(
        f"/api/projects/{body['id']}", headers=headers, json={"max_members": 2}
    )
    assert response.status_code == 409


def test_add_role_owner_only_and_respects_max_members(client, project, signup):
    headers, _, body, _ = project
    response = client.post(
        f"/api/projects/{body['id']}/roles",
        headers=headers,
        json={"title": "QA", "category": "qa_testing", "skill_ids": [], "hrs_per_week": 3},
    )
    assert response.status_code == 201
    assert response.json()["title"] == "QA"

    other = signup()
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}
    forbidden = client.post(
        f"/api/projects/{body['id']}/roles",
        headers=other_headers,
        json={"title": "Nope", "category": "backend", "skill_ids": [], "hrs_per_week": 3},
    )
    assert forbidden.status_code == 403

    # max_members is 4, owner + 2 initial slots + QA = 4. One more must fail.
    conflict = client.post(
        f"/api/projects/{body['id']}/roles",
        headers=headers,
        json={"title": "One Too Many", "category": "other", "skill_ids": [], "hrs_per_week": 3},
    )
    assert conflict.status_code == 409


def test_update_role_owner_only(client, project, signup):
    headers, _, body, _ = project
    role_id = body["role_slots"][0]["id"]

    response = client.put(
        f"/api/roles/{role_id}", headers=headers, json={"title": "Senior Backend", "status": "closed"}
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Senior Backend"
    assert response.json()["status"] == "closed"

    other = signup()
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}
    assert (
        client.put(f"/api/roles/{role_id}", headers=other_headers, json={"title": "Nope"}).status_code
        == 403
    )

    invalid = client.put(f"/api/roles/{role_id}", headers=headers, json={"status": "filled"})
    assert invalid.status_code == 422


def test_delete_project_cascades_slots_members_and_applications(client, project):
    headers, _, body, _ = project
    project_id = body["id"]
    slot = body["role_slots"][0]

    applicant = client.post(
        "/api/auth/signup",
        json={
            "email": "cascade@example.com",
            "username": "cascade",
            "password": "password123",
            "name": "Cascade Applicant",
        },
    ).json()
    applicant_headers = {"Authorization": f"Bearer {applicant['access_token']}"}
    applied = client.post(
        f"/api/roles/{slot['id']}/apply",
        headers=applicant_headers,
        json={"pitch": "I would like to join this project."},
    )
    assert applied.status_code == 201

    assert client.delete(f"/api/projects/{body['id']}", headers=headers).status_code == 204

    with client.app.state.SessionLocal() as db:
        assert (
            db.scalar(
                select(func.count())
                .select_from(RoleSlot)
                .where(RoleSlot.project_id == project_id)
            )
            == 0
        )
        assert (
            db.scalar(
                select(func.count())
                .select_from(ProjectMember)
                .where(ProjectMember.project_id == project_id)
            )
            == 0
        )
        assert (
            db.scalar(
                select(func.count())
                .select_from(Application)
                .where(Application.role_slot_id == slot["id"])
            )
            == 0
        )


def test_detail_match_and_gap_update_when_owner_adds_skills(client, project):
    headers, user, body, skill_ids = project

    # Another student sees a computed match on each open slot.
    other = client.post("/api/auth/signup", json={
        "email": "viewer@example.com", "username": "viewer", "password": "password123", "name": "Viewer"
    }).json()
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}
    detail = client.get(f"/api/projects/{body['id']}", headers=other_headers)
    assert detail.status_code == 200
    assert detail.json()["role_slots"][0]["my_match"] is not None
    assert "explanation" in detail.json()["role_slots"][0]["my_match"]

    # The owner is a member, so adding Python to their profile covers that gap.
    client.put("/api/users/me/skills", headers=headers, json={"skill_ids": [skill_ids[0]]})
    updated = client.get(f"/api/projects/{body['id']}", headers=headers).json()
    assert "Python" not in updated["missing_skills"]
    assert "Figma" in updated["missing_skills"]

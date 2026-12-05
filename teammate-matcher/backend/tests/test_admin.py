
def _admin_headers(login_as):
    headers, user = login_as("admin@otc.dev", "admin1234")
    assert user["role"] == "admin"
    return headers, user


def _create_project(client, headers, *, skill_id: int, title="Admin Test Project"):
    payload = {
        "title": title,
        "description": "A project used by the admin test suite.",
        "type": "hackathon",
        "max_members": 3,
        "role_slots": [
            {
                "title": "Cloud Engineer",
                "category": "backend",
                "skill_ids": [skill_id],
                "hrs_per_week": 5,
            }
        ],
    }
    response = client.post("/api/projects", headers=headers, json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def test_non_admin_cannot_use_admin_endpoints(seeded, login_as):
    headers, _ = login_as("demo@otc.dev")
    assert seeded.get("/api/admin/users", headers=headers).status_code == 403
    assert (
        seeded.post(
            "/api/admin/admins",
            headers=headers,
            json={
                "email": "nope@example.com",
                "username": "nope",
                "password": "password123",
                "name": "Nope",
            },
        ).status_code
        == 403
    )


def test_admin_lists_users_and_sees_project_relationships(seeded, login_as):
    headers, admin_user = _admin_headers(login_as)
    response = seeded.get("/api/admin/users", headers=headers)
    assert response.status_code == 200
    users = response.json()
    assert len(users) == 11
    assert any(user["username"] == "admin" and user["role"] == "admin" for user in users)

    omar = next(user for user in users if user["username"] == "omar")
    detail = seeded.get(f"/api/admin/users/{omar['id']}", headers=headers)
    assert detail.status_code == 200
    body = detail.json()
    assert body["managed_project_count"] == 1
    assert body["involved_project_count"] == 2
    assert {project["title"] for project in body["managed_projects"]} == {"AI Study Buddy"}
    assert {project["title"] for project in body["involved_projects"]} == {
        "Campus Ride Share",
        "Smart Attendance",
    }
    assert all(project["role"] for project in body["involved_projects"])


def test_admin_can_create_another_admin(seeded, login_as):
    headers, _ = _admin_headers(login_as)
    response = seeded.post(
        "/api/admin/admins",
        headers=headers,
        json={
            "email": "admin2@otc.dev",
            "username": "admin2",
            "password": "adminpass123",
            "name": "Second Admin",
            "major": "Operations",
        },
    )
    assert response.status_code == 201, response.text
    assert response.json()["role"] == "admin"

    new_headers, new_user = login_as("admin2", "adminpass123")
    assert new_user["role"] == "admin"
    assert seeded.get("/api/admin/users", headers=new_headers).status_code == 200


def test_admin_archive_restore_and_login_block(seeded, login_as):
    headers, _ = _admin_headers(login_as)
    omar = seeded.get("/api/admin/users", headers=headers, params={"q": "omar"}).json()[0]

    archived = seeded.post(f"/api/admin/users/{omar['id']}/archive", headers=headers)
    assert archived.status_code == 200
    assert archived.json()["is_archived"] is True

    blocked = seeded.post(
        "/api/auth/login", json={"identifier": "omar", "password": "demo1234"}
    )
    assert blocked.status_code == 403
    assert "archived" in blocked.json()["detail"].lower()

    all_users = seeded.get(
        "/api/admin/users", headers=headers, params={"include_archived": "true"}
    ).json()
    assert any(user["username"] == "omar" and user["is_archived"] for user in all_users)

    restored = seeded.post(f"/api/admin/users/{omar['id']}/restore", headers=headers)
    assert restored.status_code == 200
    assert restored.json()["is_archived"] is False
    assert seeded.post(
        "/api/auth/login", json={"identifier": "omar", "password": "demo1234"}
    ).status_code == 200


def test_admin_cannot_archive_or_delete_self(seeded, login_as):
    headers, admin_user = _admin_headers(login_as)
    assert (
        seeded.post(f"/api/admin/users/{admin_user['id']}/archive", headers=headers).status_code
        == 409
    )
    assert (
        seeded.delete(f"/api/admin/users/{admin_user['id']}", headers=headers).status_code == 409
    )


def test_admin_deletes_user_and_cascades_projects(seeded, login_as, signup):
    headers, _ = _admin_headers(login_as)
    owner = signup(email="delete-me@example.com", username="delete_me")
    owner_headers = {"Authorization": f"Bearer {owner['access_token']}"}

    category = seeded.post(
        "/api/admin/skill-categories", headers=headers, json={"name": "Temp Category"}
    ).json()
    skill = seeded.post(
        "/api/admin/skills",
        headers=headers,
        json={"name": "TempSkill", "category_id": category["id"]},
    ).json()
    project = _create_project(seeded, owner_headers, skill_id=skill["id"], title="Delete Me Project")

    deleted = seeded.delete(f"/api/admin/users/{owner['user']['id']}", headers=headers)
    assert deleted.status_code == 204
    assert seeded.get(f"/api/projects/{project['id']}", headers=headers).status_code == 404


def test_admin_manages_skill_categories_and_subskills(seeded, login_as):
    headers, _ = _admin_headers(login_as)
    category = seeded.post(
        "/api/admin/skill-categories", headers=headers, json={"name": "Robotics"}
    )
    assert category.status_code == 201
    category_body = category.json()

    duplicate = seeded.post(
        "/api/admin/skill-categories", headers=headers, json={"name": "robotics"}
    )
    assert duplicate.status_code == 409

    skill = seeded.post(
        "/api/admin/skills",
        headers=headers,
        json={"name": "ROS", "category_id": category_body["id"]},
    )
    assert skill.status_code == 201
    skill_body = skill.json()
    assert skill_body["category_id"] == category_body["id"]

    updated = seeded.put(
        f"/api/admin/skills/{skill_body['id']}",
        headers=headers,
        json={"name": "ROS 2"},
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "ROS 2"

    blocked_delete = seeded.delete(
        f"/api/admin/skill-categories/{category_body['id']}", headers=headers
    )
    assert blocked_delete.status_code == 409

    assert seeded.delete(f"/api/admin/skills/{skill_body['id']}", headers=headers).status_code == 204
    assert (
        seeded.delete(f"/api/admin/skill-categories/{category_body['id']}", headers=headers).status_code
        == 204
    )


def test_user_category_selection_expands_matching(seeded, login_as, signup):
    admin_headers, _ = _admin_headers(login_as)
    category = seeded.post(
        "/api/admin/skill-categories", headers=admin_headers, json={"name": "Cloud"}
    ).json()
    skill = seeded.post(
        "/api/admin/skills",
        headers=admin_headers,
        json={"name": "AWS", "category_id": category["id"]},
    ).json()

    owner = signup(email="owner-cloud@example.com", username="owner_cloud")
    owner_headers = {"Authorization": f"Bearer {owner['access_token']}"}
    project = _create_project(seeded, owner_headers, skill_id=skill["id"])

    student = signup(email="student-cloud@example.com", username="student_cloud")
    student_headers = {"Authorization": f"Bearer {student['access_token']}"}
    seeded.put(
        "/api/users/me",
        headers=student_headers,
        json={"weekly_hours": 10, "motivations": ["hackathon"]},
    )
    selected = seeded.put(
        "/api/users/me/skill-categories",
        headers=student_headers,
        json={"category_ids": [category["id"]]},
    )
    assert selected.status_code == 200
    assert [item["name"] for item in selected.json()["skill_categories"]] == ["Cloud"]

    detail = seeded.get(f"/api/projects/{project['id']}", headers=student_headers)
    assert detail.status_code == 200
    slot = detail.json()["role_slots"][0]
    assert "AWS" in slot["my_match"]["skills_matched"]
    assert slot["my_match"]["score"] == 100


def test_skill_categories_are_visible_to_every_authenticated_user(seeded, login_as):
    headers, _ = login_as("demo@otc.dev")
    response = seeded.get("/api/skill-categories", headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 9
    assert any(category["name"] == "Data & AI" for category in body)
    assert all("skills" in category for category in body)

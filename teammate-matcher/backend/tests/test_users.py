import uuid


def test_profile_requires_auth(client):
    assert client.get("/api/users/me").status_code == 401
    assert client.put("/api/users/me", json={"name": "Nope"}).status_code == 401


def test_update_profile(client, auth):
    headers, user, _ = auth
    response = client.put(
        "/api/users/me",
        headers=headers,
        json={
            "name": "Updated Name",
            "major": "Software Engineering",
            "availability_status": "open_to_offers",
            "weekly_hours": 14,
            "motivations": ["hackathon", "startup"],
            "portfolio_url": "https://example.com/portfolio",
            "github_url": "https://github.com/example",
        },
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["name"] == "Updated Name"
    assert body["major"] == "Software Engineering"
    assert body["availability_status"] == "open_to_offers"
    assert body["weekly_hours"] == 14
    assert body["motivations"] == ["hackathon", "startup"]
    assert body["portfolio_url"] == "https://example.com/portfolio"
    assert body["github_url"] == "https://github.com/example"


def test_update_profile_rejects_invalid_values(client, auth):
    headers, _, _ = auth
    assert (
        client.put(
            "/api/users/me", headers=headers, json={"availability_status": "retired"}
        ).status_code
        == 422
    )
    assert (
        client.put("/api/users/me", headers=headers, json={"motivations": ["napping"]}).status_code
        == 422
    )
    assert (
        client.put("/api/users/me", headers=headers, json={"weekly_hours": 500}).status_code == 422
    )
    assert (
        client.put(
            "/api/users/me", headers=headers, json={"portfolio_url": "javascript:alert(1)"}
        ).status_code
        == 422
    )
    assert (
        client.put("/api/users/me", headers=headers, json={"is_guest": True}).status_code == 422
    )
    assert (
        client.put("/api/users/me", headers=headers, json={"availability_status": None}).status_code
        == 422
    )


def test_public_profile_hides_private_fields(client, auth, signup):
    headers, _, _ = auth
    other = signup(name="Other Student")
    response = client.get(f"/api/users/{other['user']['id']}", headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Other Student"
    assert body["username"]
    assert "email" not in body
    assert "password_hash" not in body
    assert "is_guest" not in body


def test_public_profile_unknown_and_malformed(client, auth):
    headers, _, _ = auth
    assert client.get(f"/api/users/{uuid.uuid4()}", headers=headers).status_code == 404
    assert client.get("/api/users/not-a-uuid", headers=headers).status_code == 422


def test_replace_skills(client, auth):
    headers, _, _ = auth

    python = client.post("/api/skills", headers=headers, json={"name": "Python"}).json()
    sql = client.post("/api/skills", headers=headers, json={"name": "SQL"}).json()

    response = client.put(
        "/api/users/me/skills",
        headers=headers,
        json={"skill_ids": [python["id"], sql["id"]]},
    )
    assert response.status_code == 200
    names = {skill["name"] for skill in response.json()["skills"]}
    assert names == {"Python", "SQL"}

    cleared = client.put("/api/users/me/skills", headers=headers, json={"skill_ids": []})
    assert cleared.status_code == 200
    assert cleared.json()["skills"] == []


def test_replace_skills_rejects_unknown_id(client, auth):
    headers, _, _ = auth
    response = client.put(
        "/api/users/me/skills",
        headers=headers,
        json={"skill_ids": [999999]},
    )
    assert response.status_code == 404
    assert response.json()["detail"]["missing"]

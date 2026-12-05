def test_skills_require_auth(client):
    assert client.get("/api/skills").status_code == 401
    assert client.post("/api/skills", json={"name": "Python"}).status_code == 401


def test_create_custom_skill(client, auth):
    headers, _, _ = auth
    response = client.post("/api/skills", headers=headers, json={"name": "  Rust  "})
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Rust"
    assert body["is_custom"] is True


def test_create_skill_dedupes_case_insensitively(client, auth):
    headers, _, _ = auth
    first = client.post("/api/skills", headers=headers, json={"name": "GraphQL"})
    assert first.status_code == 201
    second = client.post("/api/skills", headers=headers, json={"name": "graphql"})
    assert second.status_code == 200
    assert second.json()["id"] == first.json()["id"]


def test_create_skill_validates_name(client, auth):
    headers, _, _ = auth
    assert client.post("/api/skills", headers=headers, json={"name": "   "}).status_code == 422
    assert (
        client.post("/api/skills", headers=headers, json={"name": "x" * 41}).status_code == 422
    )
    assert (
        client.post("/api/skills", headers=headers, json={"name": "Valid", "is_custom": False}).status_code
        == 422
    )


def test_search_skills(client, auth):
    headers, _, _ = auth
    client.post("/api/skills", headers=headers, json={"name": "RustLang"})
    client.post("/api/skills", headers=headers, json={"name": "Python"})

    response = client.get("/api/skills", headers=headers, params={"q": "rust"})
    assert response.status_code == 200
    names = [skill["name"] for skill in response.json()]
    assert names == ["RustLang"]

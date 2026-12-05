import uuid

from app.models import ProjectMember

P1 = "00000201-0000-4000-8000-000000000201"
P14 = "00000214-0000-4000-8000-000000000214"
P15 = "00000215-0000-4000-8000-000000000215"

VALID_PITCH = "I can help build and test this project."
VALID_LINK = "https://github.com/example/project"


def _slot(client, headers, project_id, *, index=0, status=None):
    detail = client.get(f"/api/projects/{project_id}", headers=headers).json()
    slots = [
        slot
        for slot in detail["role_slots"]
        if status is None or slot["status"] == status
    ]
    return slots[index]


def _create_project(client, headers, *, max_members=4, slot_count=2, title="Application Test"):
    skill = client.post("/api/skills", headers=headers, json={"name": "Python"}).json()
    payload = {
        "title": title,
        "description": "A project used to test the application flow.",
        "type": "hackathon",
        "max_members": max_members,
        "role_slots": [
            {
                "title": f"Role {index}",
                "category": "backend",
                "skill_ids": [skill["id"]],
                "hrs_per_week": 5,
            }
            for index in range(slot_count)
        ],
    }
    response = client.post("/api/projects", headers=headers, json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def test_apply_creates_pending_application_with_stored_score(seeded, login_as):
    demo_headers, _ = login_as("demo@otc.dev")
    slot = _slot(seeded, demo_headers, P1)

    response = seeded.post(
        f"/api/roles/{slot['id']}/apply",
        headers=demo_headers,
        json={"pitch": VALID_PITCH, "link": VALID_LINK},
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["status"] == "pending"
    assert body["score"] == body["breakdown"]["score"]
    assert body["link"] == VALID_LINK
    assert body["project_title"] == "Campus Ride Share"
    assert "explanation" in body["breakdown"]

    mine = seeded.get("/api/applications/mine", headers=demo_headers).json()
    assert [application["id"] for application in mine] == [body["id"]]


def test_apply_rejects_duplicates_own_project_and_filled_slots(seeded, login_as):
    demo_headers, _ = login_as("demo@otc.dev")
    slot = _slot(seeded, demo_headers, P1)
    assert (
        seeded.post(
            f"/api/roles/{slot['id']}/apply",
            headers=demo_headers,
            json={"pitch": VALID_PITCH},
        ).status_code
        == 201
    )
    duplicate = seeded.post(
        f"/api/roles/{slot['id']}/apply",
        headers=demo_headers,
        json={"pitch": VALID_PITCH},
    )
    assert duplicate.status_code == 409

    owner_headers, _ = login_as("lead@otc.dev")
    own = seeded.post(
        f"/api/roles/{slot['id']}/apply",
        headers=owner_headers,
        json={"pitch": VALID_PITCH},
    )
    assert own.status_code == 409

    filled_slot = _slot(seeded, demo_headers, P14, status="filled")
    filled = seeded.post(
        f"/api/roles/{filled_slot['id']}/apply",
        headers=demo_headers,
        json={"pitch": VALID_PITCH},
    )
    assert filled.status_code == 409

    closed_slot = _slot(seeded, demo_headers, P15)
    closed = seeded.post(
        f"/api/roles/{closed_slot['id']}/apply",
        headers=demo_headers,
        json={"pitch": VALID_PITCH},
    )
    assert closed.status_code == 409


def test_apply_validates_pitch_and_link(seeded, login_as):
    demo_headers, _ = login_as("demo@otc.dev")
    slot = _slot(seeded, demo_headers, P1)

    assert (
        seeded.post(
            f"/api/roles/{slot['id']}/apply",
            headers=demo_headers,
            json={"pitch": "too short"},
        ).status_code
        == 422
    )
    assert (
        seeded.post(
            f"/api/roles/{slot['id']}/apply",
            headers=demo_headers,
            json={"pitch": "x" * 501},
        ).status_code
        == 422
    )
    assert (
        seeded.post(
            f"/api/roles/{slot['id']}/apply",
            headers=demo_headers,
            json={"pitch": "          x"},
        ).status_code
        == 422
    )
    assert (
        seeded.post(
            f"/api/roles/{slot['id']}/apply",
            headers=demo_headers,
            json={"pitch": VALID_PITCH, "link": "javascript:alert(1)"},
        ).status_code
        == 422
    )
    assert (
        seeded.post(
            f"/api/roles/{slot['id']}/apply", json={"pitch": VALID_PITCH}
        ).status_code
        == 401
    )
    assert (
        seeded.post(
            f"/api/roles/{uuid.uuid4()}/apply",
            headers=demo_headers,
            json={"pitch": VALID_PITCH},
        ).status_code
        == 404
    )


def test_withdraw_only_own_pending_application(seeded, login_as, signup):
    demo_headers, _ = login_as("demo@otc.dev")
    slot = _slot(seeded, demo_headers, P1)
    application = seeded.post(
        f"/api/roles/{slot['id']}/apply",
        headers=demo_headers,
        json={"pitch": VALID_PITCH},
    ).json()

    other = signup()
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}
    assert (
        seeded.delete(
            f"/api/applications/{application['id']}", headers=other_headers
        ).status_code
        == 404
    )

    withdrawn = seeded.delete(
        f"/api/applications/{application['id']}", headers=demo_headers
    )
    assert withdrawn.status_code == 200
    assert withdrawn.json()["status"] == "withdrawn"
    assert (
        seeded.delete(
            f"/api/applications/{application['id']}", headers=demo_headers
        ).status_code
        == 409
    )


def test_owner_lists_applicants_sorted_and_non_owner_is_forbidden(seeded, login_as):
    owner_headers, _ = login_as("lead@otc.dev")
    response = seeded.get(f"/api/projects/{P1}/applications", headers=owner_headers)
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 2
    scores = [application["score"] for application in body]
    assert scores == sorted(scores, reverse=True)
    assert all(application["applicant"]["name"] for application in body)
    assert all("email" not in application["applicant"] for application in body)

    demo_headers, _ = login_as("demo@otc.dev")
    assert seeded.get(f"/api/projects/{P1}/applications", headers=demo_headers).status_code == 403


def test_accept_is_transactional_and_auto_declines_other_applicants(seeded, login_as):
    demo_headers, _ = login_as("demo@otc.dev")
    slot = _slot(seeded, demo_headers, P1)
    demo_application = seeded.post(
        f"/api/roles/{slot['id']}/apply",
        headers=demo_headers,
        json={"pitch": VALID_PITCH},
    ).json()

    owner_headers, _ = login_as("lead@otc.dev")
    applications = seeded.get(f"/api/projects/{P1}/applications", headers=owner_headers).json()
    omar_application = next(
        application for application in applications if application["applicant"]["name"] == "Omar Haddad"
    )

    accepted = seeded.post(
        f"/api/applications/{omar_application['id']}/accept", headers=owner_headers
    )
    assert accepted.status_code == 200, accepted.text
    assert accepted.json()["status"] == "accepted"

    # The other pending application to the same slot is auto-declined.
    mine = seeded.get("/api/applications/mine", headers=demo_headers).json()
    assert next(item for item in mine if item["id"] == demo_application["id"])["status"] == "declined"

    detail = seeded.get(f"/api/projects/{P1}", headers=owner_headers).json()
    accepted_slot = next(item for item in detail["role_slots"] if item["id"] == slot["id"])
    assert accepted_slot["status"] == "filled"
    assert accepted_slot["filled_by_user_id"] == omar_application["applicant_id"]
    assert any(member["name"] == "Omar Haddad" for member in detail["members"])
    assert detail["member_count"] == 2

    again = seeded.post(
        f"/api/applications/{omar_application['id']}/accept", headers=owner_headers
    )
    assert again.status_code == 409


def test_accept_and_decline_are_owner_only(seeded, login_as):
    demo_headers, _ = login_as("demo@otc.dev")
    owner_headers, _ = login_as("lead@otc.dev")
    applications = seeded.get(f"/api/projects/{P1}/applications", headers=owner_headers).json()
    omar_application = next(
        application for application in applications if application["applicant"]["name"] == "Omar Haddad"
    )

    # The applicant cannot accept their own application.
    omar_headers, _ = login_as("omar@otc.dev")
    assert (
        seeded.post(
            f"/api/applications/{omar_application['id']}/accept", headers=omar_headers
        ).status_code
        == 403
    )
    assert (
        seeded.post(
            f"/api/applications/{omar_application['id']}/decline", headers=omar_headers
        ).status_code
        == 403
    )
    assert (
        seeded.post(
            f"/api/applications/{omar_application['id']}/accept", headers=demo_headers
        ).status_code
        == 403
    )
    assert (
        seeded.post(
            f"/api/applications/{omar_application['id']}/decline", headers=demo_headers
        ).status_code
        == 403
    )


def test_decline_pending_only(seeded, login_as):
    demo_headers, _ = login_as("demo@otc.dev")
    slot = _slot(seeded, demo_headers, P1)
    application = seeded.post(
        f"/api/roles/{slot['id']}/apply",
        headers=demo_headers,
        json={"pitch": VALID_PITCH},
    ).json()

    owner_headers, _ = login_as("lead@otc.dev")
    declined = seeded.post(
        f"/api/applications/{application['id']}/decline", headers=owner_headers
    )
    assert declined.status_code == 200
    assert declined.json()["status"] == "declined"

    assert (
        seeded.post(
            f"/api/applications/{application['id']}/decline", headers=owner_headers
        ).status_code
        == 409
    )
    assert (
        seeded.post(
            f"/api/applications/{application['id']}/accept", headers=owner_headers
        ).status_code
        == 409
    )


def test_project_becomes_full_when_no_open_slots_remain(client, signup):
    owner = signup()
    owner_headers = {"Authorization": f"Bearer {owner['access_token']}"}
    project = _create_project(client, owner_headers, max_members=4, slot_count=1)

    applicant = signup()
    applicant_headers = {"Authorization": f"Bearer {applicant['access_token']}"}
    slot = project["role_slots"][0]
    application = client.post(
        f"/api/roles/{slot['id']}/apply",
        headers=applicant_headers,
        json={"pitch": VALID_PITCH},
    ).json()

    accepted = client.post(
        f"/api/applications/{application['id']}/accept", headers=owner_headers
    )
    assert accepted.status_code == 200

    detail = client.get(f"/api/projects/{project['id']}", headers=owner_headers).json()
    assert detail["status"] == "full"
    assert detail["member_count"] == 2


def test_accept_fails_when_team_is_already_at_max(client, signup):
    owner = signup()
    owner_headers = {"Authorization": f"Bearer {owner['access_token']}"}
    project = _create_project(client, owner_headers, max_members=3, slot_count=2)

    first = signup()
    first_headers = {"Authorization": f"Bearer {first['access_token']}"}
    first_slot = project["role_slots"][0]
    first_application = client.post(
        f"/api/roles/{first_slot['id']}/apply",
        headers=first_headers,
        json={"pitch": VALID_PITCH},
    ).json()
    assert (
        client.post(
            f"/api/applications/{first_application['id']}/accept", headers=owner_headers
        ).status_code
        == 200
    )

    # Force the team to max_members through the DB (an extra member without a slot).
    extra = signup()
    with client.app.state.SessionLocal() as db:
        db.add(
            ProjectMember(
                project_id=uuid.UUID(project["id"]),
                user_id=uuid.UUID(extra["user"]["id"]),
            )
        )
        db.commit()

    second = signup()
    second_headers = {"Authorization": f"Bearer {second['access_token']}"}
    second_slot = project["role_slots"][1]
    second_application = client.post(
        f"/api/roles/{second_slot['id']}/apply",
        headers=second_headers,
        json={"pitch": VALID_PITCH},
    ).json()

    response = client.post(
        f"/api/applications/{second_application['id']}/accept", headers=owner_headers
    )
    assert response.status_code == 409
    assert "full" in response.json()["detail"].lower()


def test_closed_project_blocks_apply_and_accept(client, signup):
    owner = signup()
    owner_headers = {"Authorization": f"Bearer {owner['access_token']}"}
    project = _create_project(client, owner_headers, max_members=3, slot_count=1)
    slot = project["role_slots"][0]

    applicant = signup()
    applicant_headers = {"Authorization": f"Bearer {applicant['access_token']}"}
    application = client.post(
        f"/api/roles/{slot['id']}/apply",
        headers=applicant_headers,
        json={"pitch": VALID_PITCH},
    ).json()

    closed = client.put(
        f"/api/projects/{project['id']}", headers=owner_headers, json={"status": "closed"}
    )
    assert closed.status_code == 200

    other = signup()
    other_headers = {"Authorization": f"Bearer {other['access_token']}"}
    blocked_apply = client.post(
        f"/api/roles/{slot['id']}/apply",
        headers=other_headers,
        json={"pitch": VALID_PITCH},
    )
    assert blocked_apply.status_code == 409
    assert "closed" in blocked_apply.json()["detail"].lower()

    blocked_accept = client.post(
        f"/api/applications/{application['id']}/accept", headers=owner_headers
    )
    assert blocked_accept.status_code == 409
    assert "closed" in blocked_accept.json()["detail"].lower()


def test_applicant_cannot_read_applicants_or_accept(seeded, login_as):
    omar_headers, _ = login_as("omar@otc.dev")
    assert seeded.get(f"/api/projects/{P1}/applications", headers=omar_headers).status_code == 403

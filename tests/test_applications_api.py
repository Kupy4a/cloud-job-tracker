from fastapi.testclient import TestClient


def register_and_login(
    client: TestClient,
    *,
    email: str = "owner@example.com",
    password: str = "strong-password",
    full_name: str = "Owner User",
) -> dict[str, str]:
    register_response = client.post(
        "/auth/register",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert register_response.status_code == 201

    login_response = client.post(
        "/auth/login",
        json={"email": email, "password": password},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def create_application(
    client: TestClient,
    headers: dict[str, str],
    *,
    company: str = "Acme Cloud",
    position: str = "Backend Developer",
    status: str | None = None,
) -> dict:
    payload = {
        "company": company,
        "position": position,
        "job_url": "https://example.com/jobs/backend",
        "notes": "Interesting cloud backend role",
    }
    if status is not None:
        payload["status"] = status

    response = client.post("/applications", json=payload, headers=headers)
    assert response.status_code == 201
    return response.json()


def test_create_application_requires_authentication(client: TestClient):
    response = client.post(
        "/applications",
        json={"company": "Acme Cloud", "position": "Backend Developer"},
    )

    assert response.status_code == 401


def test_authenticated_user_can_create_application_with_default_status(client: TestClient):
    headers = register_and_login(client)

    response = client.post(
        "/applications",
        json={
            "company": "Acme Cloud",
            "position": "Backend Developer",
            "job_url": "https://example.com/jobs/backend",
            "notes": "Interesting cloud backend role",
        },
        headers=headers,
    )

    assert response.status_code == 201
    body = response.json()
    assert body["id"]
    assert body["company"] == "Acme Cloud"
    assert body["position"] == "Backend Developer"
    assert body["job_url"] == "https://example.com/jobs/backend"
    assert body["status"] == "saved"
    assert body["notes"] == "Interesting cloud backend role"
    assert body["created_at"]
    assert body["updated_at"]


def test_list_applications_returns_only_current_users_records(client: TestClient):
    owner_headers = register_and_login(client, email="owner@example.com")
    other_headers = register_and_login(client, email="other@example.com")
    create_application(client, owner_headers, company="OwnerCo", position="Backend Developer")
    create_application(client, other_headers, company="OtherCo", position="Python Developer")

    response = client.get("/applications", headers=owner_headers)

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["company"] == "OwnerCo"


def test_list_applications_can_filter_by_status(client: TestClient):
    headers = register_and_login(client)
    create_application(client, headers, company="SavedCo", position="Backend Developer")
    create_application(
        client,
        headers,
        company="AppliedCo",
        position="Python Developer",
        status="applied",
    )

    response = client.get("/applications?status=applied", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["company"] == "AppliedCo"
    assert body[0]["status"] == "applied"


def test_owner_can_get_application_by_id(client: TestClient):
    headers = register_and_login(client)
    application = create_application(
        client,
        headers,
        company="Acme Cloud",
        position="Backend Developer",
    )

    response = client.get(f"/applications/{application['id']}", headers=headers)

    assert response.status_code == 200
    assert response.json()["id"] == application["id"]
    assert response.json()["company"] == "Acme Cloud"


def test_other_user_cannot_get_application_by_id(client: TestClient):
    owner_headers = register_and_login(client, email="owner@example.com")
    other_headers = register_and_login(client, email="other@example.com")
    application = create_application(client, owner_headers)

    response = client.get(f"/applications/{application['id']}", headers=other_headers)

    assert response.status_code == 404


def test_owner_can_partially_update_application(client: TestClient):
    headers = register_and_login(client)
    application = create_application(
        client,
        headers,
        company="Acme Cloud",
        position="Backend Developer",
    )

    response = client.patch(
        f"/applications/{application['id']}",
        json={"status": "technical_interview", "notes": "Passed screening"},
        headers=headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == application["id"]
    assert body["company"] == "Acme Cloud"
    assert body["position"] == "Backend Developer"
    assert body["status"] == "technical_interview"
    assert body["notes"] == "Passed screening"


def test_invalid_status_returns_validation_error(client: TestClient):
    headers = register_and_login(client)
    application = create_application(client, headers)

    response = client.patch(
        f"/applications/{application['id']}",
        json={"status": "not_a_real_status"},
        headers=headers,
    )

    assert response.status_code == 422


def test_other_user_cannot_update_application(client: TestClient):
    owner_headers = register_and_login(client, email="owner@example.com")
    other_headers = register_and_login(client, email="other@example.com")
    application = create_application(client, owner_headers)

    response = client.patch(
        f"/applications/{application['id']}",
        json={"status": "offer"},
        headers=other_headers,
    )

    assert response.status_code == 404


def test_owner_can_delete_application(client: TestClient):
    headers = register_and_login(client)
    application = create_application(client, headers)

    delete_response = client.delete(f"/applications/{application['id']}", headers=headers)
    get_response = client.get(f"/applications/{application['id']}", headers=headers)

    assert delete_response.status_code == 204
    assert get_response.status_code == 404


def test_other_user_cannot_delete_application(client: TestClient):
    owner_headers = register_and_login(client, email="owner@example.com")
    other_headers = register_and_login(client, email="other@example.com")
    application = create_application(client, owner_headers)

    response = client.delete(f"/applications/{application['id']}", headers=other_headers)

    assert response.status_code == 404

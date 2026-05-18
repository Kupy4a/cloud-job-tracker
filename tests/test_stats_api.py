from fastapi.testclient import TestClient


def register_and_login(
    client: TestClient,
    *,
    email: str,
    password: str = "strong-password",
    full_name: str = "Stats User",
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
    company: str,
    status: str | None = None,
) -> dict:
    payload = {"company": company, "position": "Backend Developer"}
    if status is not None:
        payload["status"] = status

    response = client.post("/applications", json=payload, headers=headers)
    assert response.status_code == 201
    return response.json()


def test_stats_summary_requires_authentication(client: TestClient):
    response = client.get("/stats/summary")

    assert response.status_code == 401


def test_stats_summary_counts_current_users_applications_by_status(client: TestClient):
    headers = register_and_login(client, email="owner@example.com")
    create_application(client, headers, company="SavedCo")
    create_application(client, headers, company="AppliedCo", status="applied")
    create_application(client, headers, company="OfferCo", status="offer")
    create_application(client, headers, company="RejectedCo", status="rejected")

    response = client.get("/stats/summary", headers=headers)

    assert response.status_code == 200
    assert response.json() == {
        "total": 4,
        "saved": 1,
        "applied": 1,
        "screening": 0,
        "technical_interview": 0,
        "offer": 1,
        "rejected": 1,
        "archived": 0,
    }


def test_stats_summary_excludes_other_users_applications(client: TestClient):
    owner_headers = register_and_login(client, email="owner@example.com")
    other_headers = register_and_login(client, email="other@example.com")
    create_application(client, owner_headers, company="OwnerSavedCo")
    create_application(client, other_headers, company="OtherAppliedCo", status="applied")
    create_application(client, other_headers, company="OtherOfferCo", status="offer")

    response = client.get("/stats/summary", headers=owner_headers)

    assert response.status_code == 200
    assert response.json() == {
        "total": 1,
        "saved": 1,
        "applied": 0,
        "screening": 0,
        "technical_interview": 0,
        "offer": 0,
        "rejected": 0,
        "archived": 0,
    }


def test_stats_summary_returns_zeroes_for_new_user(client: TestClient):
    headers = register_and_login(client, email="empty@example.com")

    response = client.get("/stats/summary", headers=headers)

    assert response.status_code == 200
    assert response.json() == {
        "total": 0,
        "saved": 0,
        "applied": 0,
        "screening": 0,
        "technical_interview": 0,
        "offer": 0,
        "rejected": 0,
        "archived": 0,
    }

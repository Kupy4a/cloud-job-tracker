from fastapi.testclient import TestClient


def register_user(client: TestClient, email: str = "user@example.com") -> dict:
    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "strong-password",
            "full_name": "Test User",
        },
    )
    assert response.status_code == 201
    return response.json()


def login_user(client: TestClient, email: str = "user@example.com") -> str:
    response = client.post(
        "/auth/login",
        json={"email": email, "password": "strong-password"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["token_type"] == "bearer"
    assert payload["access_token"]
    return payload["access_token"]


def test_register_creates_user_without_returning_password(client: TestClient):
    payload = register_user(client)

    assert payload["email"] == "user@example.com"
    assert payload["full_name"] == "Test User"
    assert "id" in payload
    assert "created_at" in payload
    assert "password" not in payload
    assert "password_hash" not in payload


def test_register_duplicate_email_returns_409(client: TestClient):
    register_user(client)

    response = client.post(
        "/auth/register",
        json={
            "email": "user@example.com",
            "password": "another-password",
            "full_name": "Duplicate User",
        },
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Email is already registered"


def test_login_returns_bearer_token_for_valid_credentials(client: TestClient):
    register_user(client)

    token = login_user(client)

    assert isinstance(token, str)


def test_login_rejects_invalid_credentials(client: TestClient):
    register_user(client)

    response = client.post(
        "/auth/login",
        json={"email": "user@example.com", "password": "wrong-password"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_users_me_requires_authentication(client: TestClient):
    response = client.get("/users/me")

    assert response.status_code == 401


def test_users_me_returns_current_user(client: TestClient):
    register_user(client)
    token = login_user(client)

    response = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["email"] == "user@example.com"
    assert payload["full_name"] == "Test User"

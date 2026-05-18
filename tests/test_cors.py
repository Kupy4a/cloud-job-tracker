from fastapi.testclient import TestClient

from app.main import app


def test_frontend_origin_can_call_api_with_authorization_header() -> None:
    client = TestClient(app)

    response = client.options(
        "/applications",
        headers={
            "Origin": "http://127.0.0.1:5180",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "authorization",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5180"
    assert "authorization" in response.headers["access-control-allow-headers"].lower()

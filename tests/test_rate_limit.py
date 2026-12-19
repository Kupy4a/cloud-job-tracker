from fastapi.testclient import TestClient

from app.core.rate_limit import RateLimiter, auth_limiter


def test_limiter_blocks_after_max_requests_in_window():
    limiter = RateLimiter(max_requests=2, window_seconds=60)

    assert limiter.allow("1.2.3.4")
    assert limiter.allow("1.2.3.4")
    assert not limiter.allow("1.2.3.4")
    assert limiter.allow("5.6.7.8")


def test_limiter_allows_again_after_window(monkeypatch):
    now = [1000.0]
    monkeypatch.setattr("app.core.rate_limit.time.monotonic", lambda: now[0])
    limiter = RateLimiter(max_requests=1, window_seconds=60)

    assert limiter.allow("ip")
    assert not limiter.allow("ip")
    now[0] += 60
    assert limiter.allow("ip")


def test_login_returns_429_after_too_many_attempts(client: TestClient):
    body = {"email": "nobody@example.com", "password": "wrong-password"}
    for _ in range(auth_limiter.max_requests):
        assert client.post("/auth/login", json=body).status_code == 401

    response = client.post("/auth/login", json=body)

    assert response.status_code == 429
    assert response.headers["retry-after"] == "60"


def test_limit_uses_last_forwarded_address(client: TestClient):
    body = {"email": "nobody@example.com", "password": "wrong-password"}
    for i in range(auth_limiter.max_requests):
        # A client faking the first entry still lands in the same bucket.
        headers = {"X-Forwarded-For": f"10.0.0.{i}, 203.0.113.7"}
        assert client.post("/auth/login", json=body, headers=headers).status_code == 401

    headers = {"X-Forwarded-For": "10.9.9.9, 203.0.113.7"}
    assert client.post("/auth/login", json=body, headers=headers).status_code == 429

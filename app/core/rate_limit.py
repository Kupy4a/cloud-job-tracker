import time
from collections import deque

from fastapi import HTTPException, Request, status


class RateLimiter:
    """Sliding-window limiter kept in memory.

    Good enough for a single Cloud Run instance (the service runs with max-instances=1);
    several instances would need a shared store such as Redis.
    """

    def __init__(self, max_requests: int, window_seconds: float) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = {}

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        hits = self._hits.setdefault(key, deque())
        while hits and now - hits[0] >= self.window_seconds:
            hits.popleft()
        if len(hits) >= self.max_requests:
            return False
        hits.append(now)
        if len(self._hits) > 10_000:
            self._hits = {key: hits}
        return True

    def reset(self) -> None:
        self._hits.clear()


# Password hashing is CPU-heavy, so brute force on /auth would also cost money.
auth_limiter = RateLimiter(max_requests=10, window_seconds=60)


def client_ip(request: Request) -> str:
    # Cloud Run appends the real client address to X-Forwarded-For, so the last entry
    # is the one a client can't fake.
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[-1].strip()
    return request.client.host if request.client else "unknown"


def limit_auth_requests(request: Request) -> None:
    if not auth_limiter.allow(client_ip(request)):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many attempts, try again in a minute",
            headers={"Retry-After": "60"},
        )

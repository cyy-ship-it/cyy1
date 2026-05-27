"""Rate limiting middleware using Redis."""

import time
import asyncio
from typing import Dict, Tuple, Optional
from collections import defaultdict

from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware


class InMemoryRateLimiter:
    """Simple in-memory rate limiter (fallback when Redis is unavailable).

    Thread-safe using asyncio.Lock for async environments.
    """

    def __init__(self):
        self._requests: Dict[str, list] = defaultdict(list)
        self._lock = asyncio.Lock()

    async def check_rate_limit(
        self, key: str, max_requests: int = 60, window_seconds: int = 60
    ) -> Tuple[bool, int]:
        """Check if request is within rate limit.

        Returns:
            Tuple of (is_allowed, remaining_requests)
        """
        now = time.time()
        window_start = now - window_seconds

        async with self._lock:
            # Clean old requests
            self._requests[key] = [
                req_time for req_time in self._requests[key]
                if req_time > window_start
            ]

            # Check limit
            if len(self._requests[key]) >= max_requests:
                return False, 0

            # Add current request
            self._requests[key].append(now)
            remaining = max_requests - len(self._requests[key])

        return True, remaining


# Global rate limiter instance
_rate_limiter = InMemoryRateLimiter()

# Rate limit configurations per route pattern
RATE_LIMIT_CONFIGS = {
    "default": {"max_requests": 60, "window_seconds": 60},       # 60 req/min
    "auth": {"max_requests": 10, "window_seconds": 60},          # 10 req/min for auth
    "ai": {"max_requests": 20, "window_seconds": 60},            # 20 req/min for AI
    "export": {"max_requests": 5, "window_seconds": 60},         # 5 req/min for exports
}


def get_rate_limit_config(path: str) -> dict:
    """Get rate limit config based on request path."""
    if "/auth/" in path:
        return RATE_LIMIT_CONFIGS["auth"]
    if "/ai/" in path or "/generate" in path or "/tutor/" in path:
        return RATE_LIMIT_CONFIGS["ai"]
    if "/export" in path:
        return RATE_LIMIT_CONFIGS["export"]
    return RATE_LIMIT_CONFIGS["default"]


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware for rate limiting requests."""

    async def dispatch(self, request: Request, call_next):
        # Skip rate limiting for health check
        if request.url.path == "/api/health":
            return await call_next(request)

        # Get client IP
        client_ip = request.client.host if request.client else "unknown"

        # Get rate limit config for this path
        config = get_rate_limit_config(request.url.path)

        # Create rate limit key
        rate_limit_key = f"{client_ip}:{request.url.path}"

        # Check rate limit
        is_allowed, remaining = await _rate_limiter.check_rate_limit(
            key=rate_limit_key,
            max_requests=config["max_requests"],
            window_seconds=config["window_seconds"],
        )

        if not is_allowed:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail={
                    "error": "Too many requests",
                    "message": f"Rate limit exceeded. Max {config['max_requests']} requests per {config['window_seconds']} seconds.",
                    "retry_after_seconds": config["window_seconds"],
                },
            )

        response = await call_next(request)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Limit"] = str(config["max_requests"])
        return response

import asyncio
import time
from collections import deque

from starlette.responses import JSONResponse


class RateLimitMiddleware:

    def __init__(
        self,
        app,
        max_requests: int = 120,
        window_seconds: int = 60,
        max_clients: int = 10000,
    ):
        self.app = app
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.max_clients = max_clients

        self.requests = {}
        self.lock = asyncio.Lock()

        self.excluded_paths = {
            "/",
            "/health",
            "/docs",
            "/openapi.json",
            "/redoc",
        }

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")

        if path in self.excluded_paths:
            await self.app(scope, receive, send)
            return

        client = scope.get("client")
        client_ip = client[0] if client else "unknown"

        now = time.monotonic()
        retry_after = None

        async with self.lock:
            if client_ip not in self.requests:
                if len(self.requests) >= self.max_clients:
                    oldest_key = min(
                        self.requests,
                        key=lambda key: self.requests[key][-1]
                        if self.requests[key]
                        else 0,
                    )
                    self.requests.pop(oldest_key, None)

                self.requests[client_ip] = deque()

            timestamps = self.requests[client_ip]

            while (
                timestamps
                and now - timestamps[0] >= self.window_seconds
            ):
                timestamps.popleft()

            if len(timestamps) >= self.max_requests:
                retry_after = max(
                    1,
                    int(
                        self.window_seconds
                        - (now - timestamps[0])
                    ),
                )
            else:
                timestamps.append(now)

        if retry_after is not None:
            response = JSONResponse(
                status_code=429,
                content={
                    "error": "rate_limit_exceeded",
                    "message": "Too many requests. Please try again later.",
                    "retry_after_seconds": retry_after,
                },
                headers={
                    "Retry-After": str(retry_after),
                },
            )

            await response(scope, receive, send)
            return

        await self.app(scope, receive, send)

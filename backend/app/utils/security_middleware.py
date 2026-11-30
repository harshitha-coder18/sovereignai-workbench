from fastapi import Request
from starlette.responses import JSONResponse


class RequestSecurityMiddleware:

    def __init__(
        self,
        app,
        max_body_size: int = 55 * 1024 * 1024,
    ):
        self.app = app
        self.max_body_size = max_body_size

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive=receive)

        content_length = request.headers.get("content-length")

        if content_length:
            try:
                body_size = int(content_length)
            except ValueError:
                response = JSONResponse(
                    status_code=400,
                    content={
                        "error": "invalid_content_length",
                        "message": "Invalid request size header.",
                    },
                )
                await response(scope, receive, send)
                return

            if body_size < 0 or body_size > self.max_body_size:
                response = JSONResponse(
                    status_code=413,
                    content={
                        "error": "request_too_large",
                        "message": "Request body exceeds the allowed size.",
                    },
                )
                await response(scope, receive, send)
                return

        await self.app(scope, receive, send)

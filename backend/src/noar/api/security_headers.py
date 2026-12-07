"""Security headers on every API response (ADR 0012).

Pure ASGI instead of Starlette's BaseHTTPMiddleware, which wraps the body and
does not play well with the long-lived SSE streams in noar.api.routers.realtime:
this only touches the response start message and never the body.
"""

from starlette.types import ASGIApp, Message, Receive, Scope, Send

SECURITY_HEADERS: list[tuple[bytes, bytes]] = [
    # JSON must never be sniffed into HTML or script.
    (b"x-content-type-options", b"nosniff"),
    # Nothing here is meant to be framed, including the /docs page.
    (b"x-frame-options", b"DENY"),
    (b"referrer-policy", b"no-referrer"),
]


class SecurityHeadersMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_with_headers(message: Message) -> None:
            if message["type"] == "http.response.start":
                present = {name.lower() for name, _ in message.get("headers", [])}
                extra = [(k, v) for k, v in SECURITY_HEADERS if k not in present]
                message["headers"] = [*message.get("headers", []), *extra]
            await send(message)

        await self.app(scope, receive, send_with_headers)

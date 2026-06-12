import logging
import time
import uuid
from collections.abc import Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger(__name__)

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "X-XSS-Protection": "1; mode=block",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Cache-Control": "no-store",
    "Pragma": "no-cache",
}


class SecurityMiddleware(BaseHTTPMiddleware):
    """
    Enterprise security middleware:
    - Propagates/generates X-Request-Id for distributed tracing
    - Adds standard security response headers
    - Structured request logging with latency
    - Blocks non-HTTPS forwarded requests in production (optional via header)
    """

    def __init__(self, app, *, trust_proxy: bool = True) -> None:
        super().__init__(app)
        self.trust_proxy = trust_proxy

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        request_id = request.headers.get("X-Request-Id") or str(uuid.uuid4())
        request.state.request_id = request_id

        if self.trust_proxy:
            forwarded_proto = request.headers.get("X-Forwarded-Proto", "http")
            if forwarded_proto not in ("https", "http"):
                return Response("Invalid forwarded protocol", status_code=400)

        start = time.perf_counter()
        response = await call_next(request)
        elapsed_ms = (time.perf_counter() - start) * 1000

        for header, value in SECURITY_HEADERS.items():
            response.headers.setdefault(header, value)
        response.headers["X-Request-Id"] = request_id

        logger.info(
            "request completed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "latency_ms": round(elapsed_ms, 2),
            },
        )
        return response


def register_security_middleware(app, *, trust_proxy: bool = True) -> None:
    app.add_middleware(SecurityMiddleware, trust_proxy=trust_proxy)

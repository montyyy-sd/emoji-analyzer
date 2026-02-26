"""HTTP middleware for request tracing (request-id + latency logging)."""

import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from app.observability.logger import logger


class RequestTracingMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        req_id = uuid.uuid4().hex[:8]
        start = time.perf_counter()

        logger.info("[%s] → %s %s", req_id, request.method, request.url.path)

        response: Response = await call_next(request)
        elapsed_ms = (time.perf_counter() - start) * 1000

        logger.info(
            "[%s] ← %s %s %d (%.1f ms)",
            req_id,
            request.method,
            request.url.path,
            response.status_code,
            elapsed_ms,
        )
        response.headers["X-Request-ID"] = req_id
        return response

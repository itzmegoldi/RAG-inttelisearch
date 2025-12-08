"""Shared dependencies for FastAPI endpoints."""

import uuid
from typing import Annotated

from fastapi import Header
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from app.core.logging import get_logger, set_request_id

logger = get_logger(__name__)


def get_request_id_header(
    x_request_id: Annotated[str | None, Header(alias="X-Request-ID")] = None,
) -> str:
    """Extract or generate request ID from header."""
    if x_request_id:
        return x_request_id
    return str(uuid.uuid4())


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Middleware to set request ID in context for logging."""

    async def dispatch(self, request: Request, call_next):
        """Process request and add request ID to context."""
        # Get or generate request ID
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        set_request_id(request_id)

        # Add request ID to response headers
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id

        return response


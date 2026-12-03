import logging
import re
import time
import uuid
from collections.abc import Callable
from contextvars import ContextVar

from django.http import HttpRequest, HttpResponse

request_id_var: ContextVar[str | None] = ContextVar("request_id", default=None)

_VALID_ID = re.compile(r"^[A-Za-z0-9_-]{8,64}$")
access_log = logging.getLogger("access")


def new_request_id() -> str:
    return f"req_{uuid.uuid4().hex[:16]}"


class RequestIDMiddleware:
    """Gives every request an ID (reusing a well-formed incoming X-Request-ID), puts it on the
    response and in a contextvar for log lines, and writes one access log line.
    The access line has method, path and status only: never query strings or bodies."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        incoming = request.headers.get("X-Request-ID", "")
        request_id = incoming if _VALID_ID.fullmatch(incoming) else new_request_id()
        request.request_id = request_id  # type: ignore[attr-defined]
        token = request_id_var.set(request_id)
        start = time.perf_counter()
        status = 500  # if a later middleware raises, the access line still gets written
        try:
            response = self.get_response(request)
            response["X-Request-ID"] = request_id
            status = response.status_code
            return response
        finally:
            access_log.info(
                "request",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.path,
                    "status": status,
                    "duration_ms": round((time.perf_counter() - start) * 1000, 1),
                },
            )
            request_id_var.reset(token)

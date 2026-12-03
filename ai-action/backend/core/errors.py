"""Every non-2xx API response leaves through this envelope:
{"error": {"code", "message", "details", "request_id"}}.
Responses never contain stack traces or the values the client submitted."""

import logging
from typing import Any

from django.core.exceptions import PermissionDenied
from django.http import Http404
from rest_framework import exceptions
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

logger = logging.getLogger(__name__)

_CODE_OVERRIDES: list[tuple[type[Exception], str]] = [
    (exceptions.ValidationError, "validation_error"),
    (exceptions.AuthenticationFailed, "not_authenticated"),
    (Http404, "not_found"),
    (PermissionDenied, "permission_denied"),
]
_REDACTED = "[redacted]"


def _code(exc: Exception) -> str:
    for exc_type, code in _CODE_OVERRIDES:
        if isinstance(exc, exc_type):
            return code
    return str(getattr(exc, "default_code", "error"))


def _message(exc: Exception) -> str:
    if isinstance(exc, exceptions.ValidationError):
        return "Invalid input."
    if isinstance(exc, Http404):
        return "Not found."
    if isinstance(exc, PermissionDenied):
        return "You do not have permission to perform this action."
    detail = getattr(exc, "detail", None)
    return str(detail) if isinstance(detail, str) else "Request failed."


def _submitted_strings(data: Any) -> list[str]:
    if isinstance(data, str):
        return [data] if data else []
    if isinstance(data, dict):
        return [s for v in data.values() for s in _submitted_strings(v)]
    if isinstance(data, list | tuple):
        return [s for v in data for s in _submitted_strings(v)]
    return [str(data)] if isinstance(data, int | float) else []


def _scrub(details: Any, submitted: list[str]) -> Any:
    """Field names and messages only. Some DRF messages quote the input (e.g. invalid
    choice), and the input may be a disclosure, so any submitted value is redacted."""
    if isinstance(details, dict):
        return {k: _scrub(v, submitted) for k, v in details.items()}
    if isinstance(details, list):
        return [_scrub(v, submitted) for v in details]
    text = str(details)
    for value in sorted(submitted, key=len, reverse=True):
        text = text.replace(value, _REDACTED)
    return text


def envelope_exception_handler(exc: Exception, context: dict[str, Any]) -> Response:
    response = drf_exception_handler(exc, context)
    request = context.get("request")
    request_id = getattr(request, "request_id", None)

    if response is None:  # unhandled -> 500, never leak internals
        logger.exception("unhandled_error")
        return Response(
            {
                "error": {
                    "code": "server_error",
                    "message": "Something went wrong.",
                    "details": {},
                    "request_id": request_id,
                }
            },
            status=500,
        )

    details: Any = {}
    if isinstance(exc, exceptions.ValidationError):
        try:
            submitted = _submitted_strings(request.data) if request is not None else []
        except exceptions.ParseError:
            submitted = []
        details = _scrub(response.data, submitted)
        if not isinstance(details, dict):
            details = {"non_field_errors": details}

    response.data = {
        "error": {
            "code": _code(exc),
            "message": _message(exc),
            "details": details,
            "request_id": request_id,
        }
    }
    return response

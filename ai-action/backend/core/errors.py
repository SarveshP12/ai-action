"""Every non-2xx API response leaves through this envelope:
{"error": {"code", "message", "details", "request_id"}}.
Responses never contain stack traces or the values the client submitted."""

import logging
import re
from typing import Any

from django.core.exceptions import PermissionDenied
from django.http import Http404
from rest_framework import exceptions
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework.views import set_rollback

logger = logging.getLogger(__name__)

_CODE_OVERRIDES: list[tuple[type[Exception], str]] = [
    (exceptions.ValidationError, "validation_error"),
    (exceptions.AuthenticationFailed, "not_authenticated"),
    (Http404, "not_found"),
    (PermissionDenied, "permission_denied"),
]
_REDACTED = "[redacted]"
_GENERIC_MESSAGE = "Request failed."
# Unquoted occurrences of values shorter than this are left alone: redacting "a" or "no"
# inside DRF's fixed wording would mangle the message. Quoted ones are always redacted.
_MIN_UNQUOTED = 3


def _code(exc: Exception) -> str:
    for exc_type, code in _CODE_OVERRIDES:
        if isinstance(exc, exc_type):
            return code
    return str(getattr(exc, "default_code", "error"))


def _message(exc: Exception) -> str:
    """A fixed message per exception class. Never exc.detail: it can carry request values
    (e.g. UnsupportedMediaType echoes the Content-Type, a future APIException an f-string)."""
    if isinstance(exc, exceptions.ValidationError):
        return "Invalid input."
    if isinstance(exc, Http404):
        return "Not found."
    if isinstance(exc, PermissionDenied):
        return "You do not have permission to perform this action."
    default = str(getattr(exc, "default_detail", ""))
    return default if default and "{" not in default else _GENERIC_MESSAGE


def _submitted_strings(data: Any, top_level: bool = True) -> list[str]:
    """Every string the client sent: values at any depth, plus nested dict keys (top-level
    keys are field names). QueryDicts are read with lists() so no repeated value is missed."""
    if isinstance(data, bool) or data is None:
        return []
    if isinstance(data, str):
        return [data] if data else []
    if isinstance(data, int | float):
        return [str(data)]
    if hasattr(data, "lists"):  # QueryDict / MultiValueDict
        return [s for _, values in data.lists() for v in values for s in _submitted_strings(v)]
    if isinstance(data, dict):
        keys = [] if top_level else [str(k) for k in data if str(k)]
        return keys + [s for v in data.values() for s in _submitted_strings(v, top_level=False)]
    if isinstance(data, list | tuple):
        return [s for v in data for s in _submitted_strings(v, top_level=False)]
    return []


def _redactor(submitted: list[str]) -> re.Pattern[str] | None:
    """One alternation, longest first, applied in a single pass so a [redacted] token is
    never re-scanned and mangled by a later, shorter value."""
    patterns = []
    for value in sorted(set(submitted), key=len, reverse=True):
        quoted = re.escape(f'"{value}"')
        patterns.append(f"{quoted}|{re.escape(value)}" if len(value) >= _MIN_UNQUOTED else quoted)
    return re.compile("|".join(patterns)) if patterns else None


def _scrub(details: Any, redactor: re.Pattern[str] | None, top_level: bool = True) -> Any:
    """Field names and messages only. Some DRF messages quote the input (e.g. invalid
    choice), and the input may be a disclosure, so any submitted value is redacted, and so
    are nested keys (a DictField error is keyed by the client's own key). Top-level keys are
    field names and stay readable."""
    if isinstance(details, dict):
        return {
            (k if top_level else _scrub(k, redactor, False)): _scrub(v, redactor, False)
            for k, v in details.items()
        }
    if isinstance(details, list):
        return [_scrub(v, redactor, False) for v in details]
    text = str(details)
    return redactor.sub(_REDACTED, text) if redactor else text


def _request_values(request: Any, context: dict[str, Any]) -> list[str]:
    values = _submitted_strings(dict(context.get("kwargs") or {}), top_level=False)
    if request is None:
        return values
    values += _submitted_strings(request.query_params)
    try:
        values += _submitted_strings(request.data)
    except exceptions.ParseError:
        pass
    return values


def envelope_exception_handler(exc: Exception, context: dict[str, Any]) -> Response:
    response = drf_exception_handler(exc, context)
    request = context.get("request")
    request_id = getattr(request, "request_id", None)

    if response is None:  # unhandled -> 500, never leak internals
        # DRF only rolls back for exceptions it handles. Returning a Response here would
        # otherwise let ATOMIC_REQUESTS commit whatever the view wrote before it crashed.
        set_rollback()
        logger.exception("unhandled_error", extra={"request_id": request_id})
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
        details = _scrub(response.data, _redactor(_request_values(request, context)))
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

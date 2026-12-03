import json
import logging
import traceback
from datetime import UTC, datetime

from core.middleware.request_id import request_id_var

# Only these `extra=` keys are ever written. Anything else (a body, an email, a summary)
# passed via extra= is dropped.
ALLOWED_EXTRA = ("request_id", "path", "method", "status", "duration_ms")


class JsonFormatter(logging.Formatter):
    """Writes the message template only, never its %-args: `logger.info("x %s", email)` logs
    "x %s". Log messages are constant event names; data goes in allowlisted extra= keys."""

    def format(self, record: logging.LogRecord) -> str:
        entry: dict[str, object] = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "msg": str(record.msg),
            "request_id": getattr(record, "request_id", None) or request_id_var.get(),
        }
        for key in ALLOWED_EXTRA[1:]:
            if hasattr(record, key):
                entry[key] = getattr(record, key)
        if record.exc_info and record.exc_info[0] is not None:
            # Class name and stack frames only: the exception message may hold user input.
            entry["exc_type"] = record.exc_info[0].__name__
            entry["exc_trace"] = "".join(traceback.format_tb(record.exc_info[2]))
        return json.dumps(entry, default=str)

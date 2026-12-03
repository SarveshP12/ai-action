import json
import logging
import sys

import pytest
from django.test import Client

from core.logging import JsonFormatter


def _format(record: logging.LogRecord) -> dict[str, object]:
    return json.loads(JsonFormatter().format(record))


def _record(msg: str, args: tuple[object, ...] = (), **kwargs: object) -> logging.LogRecord:
    return logging.getLogger("test").makeRecord(
        "test",
        logging.INFO,
        __file__,
        1,
        msg,
        args,
        None,
        **kwargs,  # type: ignore[arg-type]
    )


def test_json_formatter_drops_unknown_extra_keys() -> None:
    entry = _format(_record("x", extra={"email": "a@b", "status": 200}))
    assert "email" not in entry
    assert "a@b" not in json.dumps(entry)
    assert entry["status"] == 200
    assert entry["msg"] == "x"
    assert "request_id" in entry


def test_json_formatter_drops_message_args() -> None:
    email = "@".join(["priya", "example.ac.uk"])
    entry = _format(_record("login failed for %s", (email,)))
    assert entry["msg"] == "login failed for %s"
    assert email not in json.dumps(entry)


def test_json_formatter_logs_exception_class_not_message() -> None:
    email = "@".join(["priya", "example.ac.uk"])  # runtime value, not in source frames
    try:
        raise ValueError(email)
    except ValueError:
        record = logging.getLogger("test").makeRecord(
            "test", logging.ERROR, __file__, 1, "failed", (), sys.exc_info()
        )
    entry = _format(record)
    assert entry["exc_type"] == "ValueError"
    assert email not in json.dumps(entry)


@pytest.mark.urls("core.tests.urls")
@pytest.mark.parametrize(
    ("path", "status"),
    [
        ("/api/v1/test/accepts-body", 200),
        ("/api/v1/test/validates-body", 400),  # body parsed and validated
        ("/api/v1/test/boom", 500),  # logger.exception runs
    ],
)
def test_logs_never_contain_request_body(
    client: Client, caplog: pytest.LogCaptureFixture, path: str, status: int
) -> None:
    disclosure = "I feel overwhelmed"
    email = "priya@example.ac.uk"
    with caplog.at_level(logging.DEBUG):
        response = client.post(
            path + "?note=I%20feel%20overwhelmed",
            data=json.dumps({"text": disclosure, "email": email}),
            content_type="application/json",
        )
    assert response.status_code == status
    formatter = JsonFormatter()
    lines = [formatter.format(r) for r in caplog.records]
    access = [json.loads(line) for line in lines if json.loads(line)["logger"] == "access"]
    assert access and access[0]["request_id"] == response["X-Request-ID"]
    assert access[0]["status"] == status
    text = "\n".join(lines)
    assert "overwhelmed" not in text
    assert email not in text

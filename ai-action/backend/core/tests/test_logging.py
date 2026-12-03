import json
import logging

import pytest
from django.test import Client

from core.logging import JsonFormatter


def _format(record: logging.LogRecord) -> dict[str, object]:
    return json.loads(JsonFormatter().format(record))


def test_json_formatter_drops_unknown_extra_keys() -> None:
    logger = logging.getLogger("test")
    record = logger.makeRecord(
        "test", logging.INFO, __file__, 1, "x", (), None, extra={"email": "a@b", "status": 200}
    )
    entry = _format(record)
    assert "email" not in entry
    assert "a@b" not in json.dumps(entry)
    assert entry["status"] == 200
    assert entry["msg"] == "x"
    assert "request_id" in entry


def test_json_formatter_logs_exception_class_not_message() -> None:
    email = "@".join(["priya", "example.ac.uk"])  # runtime value, not in source frames
    try:
        raise ValueError(email)
    except ValueError:
        import sys

        record = logging.getLogger("test").makeRecord(
            "test", logging.ERROR, __file__, 1, "failed", (), sys.exc_info()
        )
    entry = _format(record)
    assert entry["exc_type"] == "ValueError"
    assert email not in json.dumps(entry)


@pytest.mark.urls("core.tests.urls")
def test_logs_never_contain_request_body(client: Client, caplog: pytest.LogCaptureFixture) -> None:
    disclosure = "I feel overwhelmed"
    email = "priya@example.ac.uk"
    with caplog.at_level(logging.DEBUG):
        response = client.post(
            "/api/v1/test/accepts-body?note=" + "I%20feel%20overwhelmed",
            data=json.dumps({"text": disclosure, "email": email}),
            content_type="application/json",
        )
    assert response.status_code == 200
    formatter = JsonFormatter()
    lines = [formatter.format(r) for r in caplog.records]
    assert lines, "expected at least the access log line"
    access = [json.loads(line) for line in lines if json.loads(line)["logger"] == "access"]
    assert access and access[0]["request_id"] == response["X-Request-ID"]
    text = "\n".join(lines) + caplog.text
    assert disclosure not in text
    assert "overwhelmed" not in text
    assert email not in text

import importlib
import json
import logging

import pytest
from django.contrib.auth.models import Group
from django.test import Client, override_settings
from django.urls import clear_url_caches

from core.logging import JsonFormatter


def test_unknown_api_path_returns_404_envelope(client: Client) -> None:
    response = client.get("/api/v1/does-not-exist")
    assert response.status_code == 404
    error = response.json()["error"]
    assert error == {
        "code": "not_found",
        "message": "Not found.",
        "details": {},
        "request_id": response["X-Request-ID"],
    }


def test_unknown_api_path_returns_envelope_when_debug_true(client: Client) -> None:
    """The catch-all exists so DEBUG=True never shows Django's HTML 404 for /api/ paths.
    pytest-django forces DEBUG=False, so this re-mounts the URLs under DEBUG=True."""
    import config.urls

    try:
        with override_settings(DEBUG=True):
            importlib.reload(config.urls)
            clear_url_caches()
            not_found = client.get("/api/v1/nope")
            docs = client.get("/api/v1/docs/")
        assert not_found.status_code == 404
        assert not_found.json()["error"]["code"] == "not_found"
        assert docs.status_code == 200
    finally:
        importlib.reload(config.urls)
        clear_url_caches()


def test_wrong_method_returns_405_envelope(client: Client) -> None:
    response = client.post("/api/v1/health")
    assert response.status_code == 405
    assert response.json()["error"]["code"] == "method_not_allowed"


def test_unsupported_media_type_message_does_not_echo_content_type(client: Client) -> None:
    response = client.post("/api/v1/does-not-exist", data="x", content_type="text/secret-value")
    assert "secret-value" not in response.content.decode()


@pytest.mark.urls("core.tests.urls")
def test_unhandled_exception_returns_500_envelope(
    client: Client, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.INFO):
        response = client.get("/api/v1/test/boom")
    assert response.status_code == 500
    error = response.json()["error"]
    assert error["code"] == "server_error"
    assert error["message"] == "Something went wrong."
    assert error["request_id"] == response["X-Request-ID"]
    assert "boom" not in response.content.decode()

    # README §4 failure path 3: the log line has the request ID and the exception class only.
    formatter = JsonFormatter()
    entries = [json.loads(formatter.format(r)) for r in caplog.records]
    errors = [e for e in entries if e["msg"] == "unhandled_error"]
    assert len(errors) == 1
    assert errors[0]["exc_type"] == "RuntimeError"
    assert errors[0]["request_id"] == response["X-Request-ID"]
    assert "boom-detail" not in json.dumps(entries)


@pytest.mark.django_db(transaction=True)
@pytest.mark.urls("core.tests.urls")
def test_unhandled_exception_rolls_back_the_request_transaction(client: Client) -> None:
    """Without set_rollback(), ATOMIC_REQUESTS would commit the write before the crash.
    transaction=True: the default test transaction would hide a missing rollback."""
    response = client.post("/api/v1/test/writes-then-boom")
    assert response.status_code == 500
    assert not Group.objects.filter(name="half-done-write").exists()


@pytest.mark.urls("core.tests.urls")
def test_validation_error_details_do_not_echo_values(client: Client) -> None:
    response = client.post(
        "/api/v1/test/validates-body",
        data=json.dumps({"text": "secret phrase", "email": "not-an-email"}),
        content_type="application/json",
    )
    assert response.status_code == 400
    error = response.json()["error"]
    assert error["code"] == "validation_error"
    assert set(error["details"]) == {"text", "email"}
    assert error["details"]["text"]  # a message is still given
    body = response.content.decode()
    assert "secret phrase" not in body
    assert "not-an-email" not in body


@pytest.mark.urls("core.tests.urls")
def test_validation_redacts_every_value_of_a_multi_value_form_field(client: Client) -> None:
    response = client.post(
        "/api/v1/test/validates-tags",
        data="tags=secret+phrase&tags=calm",
        content_type="application/x-www-form-urlencoded",
    )
    assert response.status_code == 400
    assert "secret phrase" not in response.content.decode()


@pytest.mark.urls("core.tests.urls")
def test_validation_redacts_query_param_values(client: Client) -> None:
    response = client.get("/api/v1/test/validates-query", {"mood": "really low today"})
    assert response.status_code == 400
    assert "really low today" not in response.content.decode()


@pytest.mark.urls("core.tests.urls")
def test_short_values_do_not_mangle_messages(client: Client) -> None:
    response = client.post(
        "/api/v1/test/validates-body",
        data=json.dumps({"text": "e", "email": "a"}),
        content_type="application/json",
    )
    assert response.status_code == 400
    details = response.json()["error"]["details"]
    assert details["email"] == ["Enter a valid email address."]
    assert details["text"] == ["[redacted] is not a valid choice."]

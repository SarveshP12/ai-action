import json

import pytest
from django.test import Client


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


def test_wrong_method_returns_405_envelope(client: Client) -> None:
    response = client.post("/api/v1/health")
    assert response.status_code == 405
    assert response.json()["error"]["code"] == "method_not_allowed"


@pytest.mark.urls("core.tests.urls")
def test_unhandled_exception_returns_500_envelope() -> None:
    client = Client(raise_request_exception=False)
    response = client.get("/api/v1/test/boom")
    assert response.status_code == 500
    error = response.json()["error"]
    assert error["code"] == "server_error"
    assert error["message"] == "Something went wrong."
    assert error["request_id"] == response["X-Request-ID"]
    assert "boom" not in response.content.decode()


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

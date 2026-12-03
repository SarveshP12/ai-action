import re

import pytest
from django.test import Client

from core.middleware.request_id import request_id_var

GENERATED = r"req_[0-9a-f]{16}"


def test_request_id_generated_when_absent(client: Client) -> None:
    response = client.get("/api/v1/health")
    assert re.fullmatch(GENERATED, response["X-Request-ID"])


@pytest.mark.parametrize("incoming", ["abc12345XYZ", "a" * 8, "a" * 64, "req_ok-id_1"])
def test_request_id_reused_when_valid(client: Client, incoming: str) -> None:
    response = client.get("/api/v1/health", headers={"X-Request-ID": incoming})
    assert response["X-Request-ID"] == incoming


@pytest.mark.parametrize("incoming", ["<script>", "a" * 7, "a" * 65, "abc 12345", "abc\n12345"])
def test_request_id_rejected_when_malformed(client: Client, incoming: str) -> None:
    response = client.get("/api/v1/health", headers={"X-Request-ID": incoming})
    assert re.fullmatch(GENERATED, response["X-Request-ID"])


def test_request_id_context_is_reset_after_the_request(client: Client) -> None:
    client.get("/api/v1/health")
    assert request_id_var.get() is None

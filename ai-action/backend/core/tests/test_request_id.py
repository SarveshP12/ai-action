import re

from django.test import Client


def test_request_id_generated_when_absent(client: Client) -> None:
    response = client.get("/api/v1/health")
    assert re.fullmatch(r"req_[0-9a-f]{16}", response["X-Request-ID"])


def test_request_id_reused_when_valid(client: Client) -> None:
    response = client.get("/api/v1/health", headers={"X-Request-ID": "abc12345XYZ"})
    assert response["X-Request-ID"] == "abc12345XYZ"


def test_request_id_rejected_when_malformed(client: Client) -> None:
    response = client.get("/api/v1/health", headers={"X-Request-ID": "<script>"})
    assert re.fullmatch(r"req_[0-9a-f]{16}", response["X-Request-ID"])

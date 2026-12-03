import importlib

import pytest
from django.test import Client, override_settings
from django.urls import clear_url_caches


def test_health_returns_ok(client: Client) -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["version"]
    assert response["X-Request-ID"]


def test_schema_endpoint_serves_openapi(client: Client) -> None:
    response = client.get("/api/v1/schema/")
    assert response.status_code == 200
    assert response.content.decode().startswith("openapi:")


def test_docs_not_mounted_when_debug_false(client: Client) -> None:
    import config.urls

    try:
        with override_settings(DEBUG=False):
            importlib.reload(config.urls)
            clear_url_caches()
            response = client.get("/api/v1/docs/")
        assert response.status_code == 404
        assert response.json()["error"]["code"] == "not_found"
    finally:
        importlib.reload(config.urls)
        clear_url_caches()


def test_prod_settings_fail_fast_without_secret_key(monkeypatch: pytest.MonkeyPatch) -> None:
    import sys

    from django.core.exceptions import ImproperlyConfigured

    monkeypatch.delenv("SECRET_KEY", raising=False)
    monkeypatch.delitem(sys.modules, "config.settings.prod", raising=False)
    with pytest.raises(ImproperlyConfigured, match="SECRET_KEY"):
        importlib.import_module("config.settings.prod")

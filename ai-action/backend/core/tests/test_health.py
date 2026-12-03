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


PROD_REQUIRED = {
    "SECRET_KEY": "fake-secret-value-1",
    "DATABASE_URL": "postgres://u:fake-db-password@127.0.0.1:5433/x",
    "ALLOWED_HOSTS": "api.example.com",
    "CORS_ALLOWED_ORIGINS": "https://app.example.com",
    "CSRF_TRUSTED_ORIGINS": "https://app.example.com",
}


@pytest.mark.parametrize("missing", list(PROD_REQUIRED))
def test_prod_settings_fail_fast_naming_the_missing_var(
    monkeypatch: pytest.MonkeyPatch, missing: str
) -> None:
    import sys

    from django.core.exceptions import ImproperlyConfigured

    for name, value in PROD_REQUIRED.items():
        monkeypatch.setenv(name, value)
    monkeypatch.delenv(missing)
    monkeypatch.delitem(sys.modules, "config.settings.prod", raising=False)
    with pytest.raises(ImproperlyConfigured, match=missing) as excinfo:
        importlib.import_module("config.settings.prod")
    assert not any(value in str(excinfo.value) for value in PROD_REQUIRED.values())

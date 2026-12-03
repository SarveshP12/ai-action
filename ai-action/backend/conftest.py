import socket

import pytest

GEMINI_HOST = "generativelanguage.googleapis.com"


@pytest.fixture(autouse=True)
def _db_access(db: None) -> None:
    """ATOMIC_REQUESTS opens a transaction per request, so API tests need the test DB."""


@pytest.fixture(autouse=True)
def _block_real_gemini(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> None:
    """Fail any test that opens a connection to the Gemini API unless it is marked `gemini`.
    Everything else must mock the Gemini client."""
    if request.node.get_closest_marker("gemini"):
        return

    real_create_connection = socket.create_connection
    real_getaddrinfo = socket.getaddrinfo

    def guarded_create_connection(address, *args, **kwargs):  # type: ignore[no-untyped-def]
        if address[0] == GEMINI_HOST:
            pytest.fail(f"Test tried to reach {GEMINI_HOST}; mock Gemini or mark it `gemini`.")
        return real_create_connection(address, *args, **kwargs)

    def guarded_getaddrinfo(host, *args, **kwargs):  # type: ignore[no-untyped-def]
        if host == GEMINI_HOST:
            pytest.fail(f"Test tried to resolve {GEMINI_HOST}; mock Gemini or mark it `gemini`.")
        return real_getaddrinfo(host, *args, **kwargs)

    monkeypatch.setattr(socket, "create_connection", guarded_create_connection)
    monkeypatch.setattr(socket, "getaddrinfo", guarded_getaddrinfo)

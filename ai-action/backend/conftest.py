import socket
from collections.abc import Callable, Iterator
from typing import Any

import pytest

# google-genai talks to the Gemini API host, or to *-aiplatform.googleapis.com in Vertex mode.
GEMINI_HOST_SUFFIXES = ("generativelanguage.googleapis.com", "aiplatform.googleapis.com")
PROXY_VARS = ("HTTPS_PROXY", "HTTP_PROXY", "ALL_PROXY", "https_proxy", "http_proxy", "all_proxy")


@pytest.fixture(autouse=True)
def _db_access(db: None) -> None:
    """ATOMIC_REQUESTS opens a transaction per request, so API tests need the test DB."""


def is_gemini_host(host: Any) -> bool:
    return str(host).rstrip(".").lower().endswith(GEMINI_HOST_SUFFIXES)


def guard(real: Callable[..., Any], attempts: list[str], host_of: Callable[[Any], Any]):  # type: ignore[no-untyped-def]
    """Wrap a socket function so reaching Gemini is recorded and fails like a network error.
    Raising OSError (not pytest.fail) matters: retry/fallback code may catch broad exceptions,
    so the test is failed from the fixture's teardown instead, where nothing can swallow it."""

    def guarded(target, *args, **kwargs):  # type: ignore[no-untyped-def]
        host = host_of(target)
        if is_gemini_host(host):
            attempts.append(str(host))
            raise OSError(f"Blocked in tests: {host}. Mock Gemini or mark the test `gemini`.")
        return real(target, *args, **kwargs)

    return guarded


@pytest.fixture(autouse=True)
def _block_real_gemini(
    request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch
) -> Iterator[list[str]]:
    """Fail any test that tries to reach the Gemini API unless it is marked `gemini`.
    Everything else must mock the Gemini client."""
    attempts: list[str] = []
    if request.node.get_closest_marker("gemini"):
        yield attempts
        return

    for var in PROXY_VARS:  # with a proxy, the socket would go to the proxy host instead
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setattr(
        socket, "create_connection", guard(socket.create_connection, attempts, lambda a: a[0])
    )
    monkeypatch.setattr(socket, "getaddrinfo", guard(socket.getaddrinfo, attempts, lambda h: h))
    yield attempts
    if attempts:
        pytest.fail(f"Test tried to reach Gemini ({attempts[0]}); mock it or mark it `gemini`.")

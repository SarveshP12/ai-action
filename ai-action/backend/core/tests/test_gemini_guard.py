import socket

import pytest

from conftest import guard, is_gemini_host


@pytest.mark.parametrize(
    "host",
    [
        "generativelanguage.googleapis.com",
        "GENERATIVELANGUAGE.googleapis.com.",
        "europe-west2-aiplatform.googleapis.com",
    ],
)
def test_gemini_hosts_are_recognised(host: str) -> None:
    assert is_gemini_host(host)


def test_other_hosts_pass_through() -> None:
    assert not is_gemini_host("localhost")
    assert not is_gemini_host("example.com")


def test_guard_records_attempts_even_when_the_error_is_swallowed() -> None:
    attempts: list[str] = []
    guarded = guard(lambda *a, **k: "real", attempts, lambda h: h)
    try:  # a broad except in retry/fallback code must not hide the attempt
        guarded("generativelanguage.googleapis.com", 443)
    except BaseException:  # noqa: S110
        pass
    assert attempts == ["generativelanguage.googleapis.com"]
    assert guarded("localhost", 443) == "real"


def test_autouse_guard_is_installed(_block_real_gemini: list[str]) -> None:
    with pytest.raises(OSError, match="Blocked in tests"):
        socket.getaddrinfo("generativelanguage.googleapis.com", 443)
    assert _block_real_gemini == ["generativelanguage.googleapis.com"]
    _block_real_gemini.clear()  # this test means to trip the guard; don't fail it at teardown

"""Tests for the shared HTTP helper; uses httpx.MockTransport, so no network calls."""

import httpx
import pytest

from app.core import http


def _client(statuses: list[int]) -> tuple[httpx.Client, list[int]]:
    calls: list[int] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(1)
        return httpx.Response(statuses[min(len(calls), len(statuses)) - 1])

    return httpx.Client(transport=httpx.MockTransport(handler)), calls


def test_send_retries_then_succeeds() -> None:
    client, calls = _client([503, 200])
    response = http.send("GET", "http://kyc.test/x", timeout=1.0, max_attempts=3,
                         backoff_seconds=0, client=client)
    assert response.status_code == 200
    assert len(calls) == 2


def test_send_gives_up_after_max_attempts() -> None:
    client, calls = _client([503])
    with pytest.raises(http.UpstreamError):
        http.send("GET", "http://kyc.test/x", timeout=1.0, max_attempts=3,
                  backoff_seconds=0, client=client)
    assert len(calls) == 3

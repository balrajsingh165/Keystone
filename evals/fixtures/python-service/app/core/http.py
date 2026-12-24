"""Shared outbound HTTP helper. Every call has a timeout; retries are bounded."""

import time

import httpx

from app.core.logging import get_logger, trace_id_var

log = get_logger(__name__)

MAX_ATTEMPTS_CAP = 5
RETRYABLE_STATUS = frozenset({502, 503, 504})


class UpstreamError(Exception):
    """Raised when an upstream call fails after the allowed attempts."""

    def __init__(self, url: str, attempts: int, reason: str) -> None:
        super().__init__(f"{url} failed after {attempts} attempt(s): {reason}")
        self.url = url
        self.attempts = attempts
        self.reason = reason


def send(
    method: str,
    url: str,
    *,
    timeout: float,
    max_attempts: int = 1,
    backoff_seconds: float = 0.2,
    client: httpx.Client | None = None,
    headers: dict[str, str] | None = None,
    json: object | None = None,
) -> httpx.Response:
    """Send one request with a timeout, retrying transient failures up to max_attempts.

    max_attempts is capped at MAX_ATTEMPTS_CAP; the wait doubles after each failed attempt.
    Raises UpstreamError when every attempt fails with a transport error or a 502/503/504.
    """
    attempts = max(1, min(max_attempts, MAX_ATTEMPTS_CAP))
    http = client or httpx.Client()
    sent_headers = {"x-trace-id": trace_id_var.get(), **(headers or {})}
    reason = "not attempted"
    for attempt in range(1, attempts + 1):
        try:
            response = http.request(method, url, timeout=timeout, headers=sent_headers, json=json)
            if response.status_code not in RETRYABLE_STATUS:
                return response
            reason = f"status {response.status_code}"
        except httpx.TransportError as exc:
            reason = type(exc).__name__
        log.warning(
            "upstream attempt failed",
            extra={"fields": {"attempt": attempt, "reason": reason}},
        )
        if attempt < attempts:
            time.sleep(backoff_seconds * (2 ** (attempt - 1)))
    raise UpstreamError(url, attempts, reason)

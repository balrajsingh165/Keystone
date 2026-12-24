"""Shared structured logger. Every record is one JSON line carrying the trace ID."""

import json
import logging
import uuid
from contextvars import ContextVar

trace_id_var: ContextVar[str] = ContextVar("trace_id", default="-")


class JsonFormatter(logging.Formatter):
    """Formats a log record as a single JSON object."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "trace_id": trace_id_var.get(),
        }
        extra = getattr(record, "fields", None)
        if isinstance(extra, dict):
            payload.update(extra)
        return json.dumps(payload, default=str)


def configure_logging(level: str = "INFO") -> None:
    """Install the JSON formatter on the root logger once at start-up."""
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(level)


def get_logger(name: str) -> logging.Logger:
    """Return a logger; pass structured values with extra={"fields": {...}}."""
    return logging.getLogger(name)


def new_trace_id(incoming: str | None = None) -> str:
    """Use the W3C traceparent trace ID when present, otherwise start a new one."""
    if incoming and incoming.count("-") == 3:
        return incoming.split("-")[1]
    return uuid.uuid4().hex

"""FastAPI application entry point."""

from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response

from app.api import accounts, customers, loans, payments
from app.core.logging import configure_logging, new_trace_id, trace_id_var
from app.core.settings import get_settings

configure_logging(get_settings().log_level)

app = FastAPI(title="example-python-service-fixture", version="0.1.0")
app.include_router(customers.router)
app.include_router(accounts.router)
app.include_router(loans.router)
app.include_router(payments.router)


@app.middleware("http")
async def trace_id_middleware(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Bind the trace ID for the request so every log line carries it."""
    token = trace_id_var.set(new_trace_id(request.headers.get("traceparent")))
    try:
        response = await call_next(request)
        response.headers["x-trace-id"] = trace_id_var.get()
        return response
    finally:
        trace_id_var.reset(token)

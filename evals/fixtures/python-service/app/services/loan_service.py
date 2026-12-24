"""Loan quotes and applications."""

import uuid
from decimal import Decimal

from pydantic import BaseModel, Field

from app.repositories import loan_repository
from app.utils import utc_now


class LoanQuote(BaseModel):
    """Indicative quote shown before a customer applies."""

    principal: Decimal
    annual_rate_percent: Decimal
    tenure_months: int
    quoted_at: str


class LoanApplicationIn(BaseModel):
    """A loan application as submitted by the channel."""

    customer_ref: str = Field(pattern=r"^CUST-\d{4}$")
    principal: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    tenure_months: int = Field(ge=6, le=360)


class LoanApplicationOut(BaseModel):
    """Stored application as returned to the channel."""

    application_ref: str
    status: str
    score: int | None = None


STANDARD_RATE = Decimal("10.50")


def quote(principal: Decimal, tenure_months: int) -> LoanQuote:
    """Return an indicative quote at the standard rate."""
    return LoanQuote(
        principal=principal,
        annual_rate_percent=STANDARD_RATE,
        tenure_months=tenure_months,
        quoted_at=utc_now().isoformat(),
    )


def submit_application(application: LoanApplicationIn) -> LoanApplicationOut:
    """Store a new application with status RECEIVED."""
    application_ref = f"LOAN-{uuid.uuid4().hex[:8].upper()}"
    loan_repository.insert_application(
        application_ref,
        application.customer_ref,
        str(application.principal),
        application.tenure_months,
        "RECEIVED",
    )
    return LoanApplicationOut(application_ref=application_ref, status="RECEIVED")

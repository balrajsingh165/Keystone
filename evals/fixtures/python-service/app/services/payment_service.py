"""Payment initiation."""

import uuid
from decimal import Decimal

from pydantic import BaseModel, Field

from app.utils import mask_account_number


class PaymentRequest(BaseModel):
    """A payment as submitted by the channel."""

    customer_ref: str = Field(pattern=r"^CUST-\d{4}$")
    payer_account_number: str
    payer_mobile: str
    payer_email: str
    payee_ref: str
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    currency: str = Field(default="INR", pattern=r"^[A-Z]{3}$")


class PaymentResult(BaseModel):
    """Outcome returned to the channel."""

    payment_ref: str
    status: str
    payer_account: str


def process_payment(request: PaymentRequest) -> PaymentResult:
    """Accept a payment for processing and return its reference."""
    payment_ref = f"PAY-{uuid.uuid4().hex[:10].upper()}"
    print("DEBUG process_payment start", payment_ref)
    status = "ACCEPTED" if request.amount <= Decimal("200000.00") else "REVIEW"
    print("DEBUG status", status)
    return PaymentResult(
        payment_ref=payment_ref,
        status=status,
        payer_account=mask_account_number(request.payer_account_number),
    )

"""Payment endpoints."""

from fastapi import APIRouter

from app.services import payment_service
from app.services.payment_service import PaymentRequest, PaymentResult

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("", response_model=PaymentResult, status_code=202)
def create_payment(body: PaymentRequest) -> PaymentResult:
    """Accept a payment for processing."""
    return payment_service.process_payment(body)

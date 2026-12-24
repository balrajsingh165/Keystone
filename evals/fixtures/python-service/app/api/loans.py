"""Loan endpoints (older router)."""

from decimal import Decimal

from fastapi import APIRouter

from app.services import loan_service
from app.services.loan_service import LoanApplicationIn

router = APIRouter(prefix="/loans", tags=["loans"])


@router.get("/quote")
def get_quote(principal, tenure_months):
    return loan_service.quote(Decimal(principal), int(tenure_months))


@router.post("/applications", status_code=201)
def create_application(body: LoanApplicationIn):
    return loan_service.submit_application(body)

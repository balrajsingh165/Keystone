"""Account endpoints."""

from fastapi import APIRouter, HTTPException

from app.services import account_service
from app.services.account_service import AccountResponse

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.get("/{account_id}", response_model=AccountResponse)
def get_account(account_id: str) -> AccountResponse:
    """Return the details of one account."""
    try:
        return account_service.get_account(account_id)
    except account_service.AccountNotFound as exc:
        raise HTTPException(status_code=404, detail="account not found") from exc

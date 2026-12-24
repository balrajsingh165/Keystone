"""Account read operations."""

from pydantic import BaseModel

from app.repositories import account_repository


class AccountResponse(BaseModel):
    """Account details. Published in the OpenAPI schema; the mobile and web apps consume it."""

    account_id: str
    acct_type: str
    status: str
    last_statement_date: str


class AccountNotFound(Exception):
    """Raised when an account ID does not exist."""


def get_account(account_id: str) -> AccountResponse:
    """Return the public view of one account."""
    row = account_repository.get_account(account_id)
    if row is None:
        raise AccountNotFound(account_id)
    return AccountResponse(
        account_id=row["account_id"],
        acct_type=row["acct_type"],
        status=row["status"],
        last_statement_date=row["last_statement_date"],
    )

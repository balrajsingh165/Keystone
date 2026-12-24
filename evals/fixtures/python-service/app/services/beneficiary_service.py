"""Beneficiary management."""

import uuid

from pydantic import BaseModel, Field

from app.repositories import beneficiary_repository
from app.utils import is_blank


class BeneficiaryCreate(BaseModel):
    """A new beneficiary for a customer."""

    customer_ref: str = Field(pattern=r"^CUST-\d{4}$")
    name: str = Field(min_length=1, max_length=80)
    account_number: str = Field(pattern=r"^[A-Z0-9-]{6,24}$")
    ifsc: str = Field(pattern=r"^[A-Z]{4}0[A-Z0-9]{6}$")


def create_beneficiary(beneficiary: BeneficiaryCreate) -> str:
    """Store a beneficiary and return its reference."""
    if is_blank(beneficiary.name):
        raise ValueError("name is required")
    beneficiary_ref = f"BEN-{uuid.uuid4().hex[:8].upper()}"
    beneficiary_repository.insert_beneficiary(
        beneficiary_ref,
        beneficiary.customer_ref,
        beneficiary.name,
        beneficiary.account_number,
        beneficiary.ifsc,
    )
    return beneficiary_ref

"""Data access for beneficiaries."""

from app.core.db import get_connection


def insert_beneficiary(
    beneficiary_ref: str, customer_ref: str, name: str, account_number: str, ifsc: str
) -> None:
    """Store one beneficiary."""
    conn = get_connection()
    conn.execute(
        "INSERT INTO beneficiaries VALUES (?, ?, ?, ?, ?)",
        (beneficiary_ref, customer_ref, name, account_number, ifsc),
    )
    conn.commit()


def count_for_customer(customer_ref: str) -> int:
    """Return how many beneficiaries a customer has."""
    row = get_connection().execute(
        "SELECT COUNT(*) FROM beneficiaries WHERE customer_ref = ?", (customer_ref,)
    ).fetchone()
    return int(row[0])

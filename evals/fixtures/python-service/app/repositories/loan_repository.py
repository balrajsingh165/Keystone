"""Data access for loan applications."""

import sqlite3

from app.core.db import get_connection


def insert_application(
    application_ref: str, customer_ref: str, principal: str, tenure_months: int, status: str
) -> None:
    """Store a new loan application with no score yet."""
    conn = get_connection()
    conn.execute(
        "INSERT INTO loan_applications VALUES (?, ?, ?, ?, ?, NULL)",
        (application_ref, customer_ref, principal, tenure_months, status),
    )
    conn.commit()


def get_application(application_ref: str) -> sqlite3.Row | None:
    """Return one loan application, or None."""
    return get_connection().execute(
        "SELECT * FROM loan_applications WHERE application_ref = ?", (application_ref,)
    ).fetchone()

"""Data access for customers."""

import sqlite3

from app.core.db import get_connection


def get_customer(customer_ref: str) -> sqlite3.Row | None:
    """Return the customer row, or None when the reference is unknown."""
    cur = get_connection().execute(
        "SELECT * FROM customers WHERE customer_ref = ?", (customer_ref,)
    )
    return cur.fetchone()


def save_preferences(customer_ref: str, preferences_json: str) -> int:
    """Replace the stored preferences JSON; returns the number of rows changed."""
    conn = get_connection()
    cur = conn.execute(
        "UPDATE customers SET preferences = ? WHERE customer_ref = ?",
        (preferences_json, customer_ref),
    )
    conn.commit()
    return cur.rowcount


def update_address(
    customer_ref: str, line1: str, line2: str | None, city: str, pin_code: str
) -> int:
    """Overwrite the postal address; returns the number of rows changed."""
    conn = get_connection()
    cur = conn.execute(
        "UPDATE customers SET address_line1 = ?, address_line2 = ?, city = ?, pin_code = ?"
        " WHERE customer_ref = ?",
        (line1, line2, city, pin_code, customer_ref),
    )
    conn.commit()
    return cur.rowcount

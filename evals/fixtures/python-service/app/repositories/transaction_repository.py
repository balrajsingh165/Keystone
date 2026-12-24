"""Data access for transactions, settlement rows and reports."""

import sqlite3

from app.core.db import get_connection


def list_for_account(account_id: str) -> list[sqlite3.Row]:
    """Return every transaction on an account, newest first."""
    cur = get_connection().execute(
        "SELECT * FROM transactions WHERE account_id = ? ORDER BY booked_on DESC", (account_id,)
    )
    return cur.fetchall()


def fetch_pending_settlement_rows() -> list[sqlite3.Row]:
    """Return settlement rows not yet processed."""
    cur = get_connection().execute(
        "SELECT * FROM settlement_rows WHERE status = 'PENDING' ORDER BY row_ref"
    )
    return cur.fetchall()


def mark_settlement_row(row_ref: str, status: str) -> None:
    """Set the status of one settlement row."""
    conn = get_connection()
    conn.execute("UPDATE settlement_rows SET status = ? WHERE row_ref = ?", (status, row_ref))
    conn.commit()


def monthly_report(account_id, month):
    """Totals per status for one account and month (YYYY-MM). Used by the ops report."""
    sql = (
        "SELECT status, COUNT(*) AS n, SUM(CAST(amount AS REAL)) AS total FROM transactions "
        "WHERE account_id = '%s' AND booked_on LIKE '%s-%%' GROUP BY status" % (account_id, month)
    )
    return get_connection().execute(sql).fetchall()

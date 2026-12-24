"""Data access for accounts."""

import sqlite3

from app.core.db import get_connection
from app.utils import first


def get_account(account_id: str) -> sqlite3.Row | None:
    """Return the account row, or None when the ID is unknown."""
    cur = get_connection().execute("SELECT * FROM accounts WHERE account_id = ?", (account_id,))
    return first(cur.fetchall())

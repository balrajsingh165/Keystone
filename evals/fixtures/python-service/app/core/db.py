"""SQLite connection and schema with synthetic seed data."""

import sqlite3
import threading

from app.core.settings import get_settings

_lock = threading.Lock()
_conn: sqlite3.Connection | None = None

SCHEMA = """
CREATE TABLE customers (customer_ref TEXT PRIMARY KEY, full_name TEXT, mobile TEXT, email TEXT,
    address_line1 TEXT, address_line2 TEXT, city TEXT, pin_code TEXT, preferences TEXT);
CREATE TABLE accounts (account_id TEXT PRIMARY KEY, customer_ref TEXT, account_number TEXT,
    acct_type TEXT, status TEXT, last_statement_date TEXT, opened_on TEXT);
CREATE TABLE transactions (txn_ref TEXT PRIMARY KEY, account_id TEXT, booked_on TEXT,
    amount TEXT, currency TEXT, status TEXT);
CREATE TABLE settlement_rows (row_ref TEXT PRIMARY KEY, txn_ref TEXT, amount TEXT, status TEXT);
CREATE TABLE beneficiaries (beneficiary_ref TEXT PRIMARY KEY, customer_ref TEXT, name TEXT,
    account_number TEXT, ifsc TEXT);
CREATE TABLE loan_applications (application_ref TEXT PRIMARY KEY, customer_ref TEXT,
    principal TEXT, tenure_months INTEGER, status TEXT, score INTEGER);
"""

SEED = """
INSERT INTO customers VALUES ('CUST-0001', 'Test Customer One', 'MOBILE-REDACTED',
    'EMAIL-REDACTED', '1 Sample Street', NULL, 'Sampletown', '400001', '{}');
INSERT INTO accounts VALUES ('ACC-0001', 'CUST-0001', 'ACCTNO-REDACTED-0001', 'SAV', 'ACTIVE',
    '30-11-2026', '2021-04-01');
INSERT INTO transactions VALUES ('TXN-0001', 'ACC-0001', '2026-11-02', '1500.00', 'INR', 'POSTED');
INSERT INTO transactions VALUES ('TXN-0002', 'ACC-0001', '2026-11-05', '250.50', 'INR', 'PENDING');
INSERT INTO settlement_rows VALUES ('ROW-0001', 'TXN-0001', '1500.00', 'PENDING');
INSERT INTO settlement_rows VALUES ('ROW-0002', 'TXN-0002', '250.50', 'PENDING');
INSERT INTO settlement_rows VALUES ('ROW-0003', 'TXN-0003', '12,00.0O', 'PENDING');
"""


def get_connection() -> sqlite3.Connection:
    """Return the shared connection, creating and seeding it on first use."""
    global _conn
    with _lock:
        if _conn is None:
            _conn = sqlite3.connect(get_settings().database_path, check_same_thread=False)
            _conn.row_factory = sqlite3.Row
            _conn.executescript(SCHEMA + SEED)
        return _conn


def reset_connection() -> None:
    """Drop the shared connection so the next call starts from fresh seed data (tests)."""
    global _conn
    with _lock:
        if _conn is not None:
            _conn.close()
        _conn = None

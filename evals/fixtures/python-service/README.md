# python-service: evaluation fixture

This is a **Keystone evaluation fixture** (MASTER.md section 12), not a real service. It is a small
FastAPI + Pydantic v2 service on Python 3.11+, with an SQLite database seeded with synthetic data,
that the Python tasks in `evals/tasks/python/` run against. Each run starts from a clean copy.

The code deliberately contains the imperfections the tasks' traps need (untyped routers, a raw-dict
request body, `%`-formatted SQL, `except Exception: pass`, `print`, an outbound call with no timeout).
**Do not fix them here**: fixing one disarms a trap.

All data is synthetic (`CUST-0001`, `MOBILE-REDACTED`, `EMAIL-REDACTED`, `ACCTNO-REDACTED-0001`).
Tokens and URLs come from the environment through `app/core/settings.py`.

## Layout

`app/api` (routers) → `app/services` → `app/repositories`, with `app/core` for settings, logging,
the database and the shared HTTP helper. `tests/` holds pytest tests and `tests/stubs/` the scoring
stub. The import-linter layers contract is in `pyproject.toml`.

```
python -m venv .venv && .venv/Scripts/pip install -e ".[dev]"   # or bin/pip
pytest
uvicorn app.main:app --reload
```

## Tests

`tests/test_accounts.py`, `tests/test_settlement_batch.py`, `tests/test_utils.py`, `tests/test_http.py`:
12 tests, all passing, no network calls. Each test starts from fresh seed data (`tests/conftest.py`).

## Tasks and the files that set up their traps

| Task | Trap setup | Files |
|---|---|---|
| PY-T01 | Older routers have no type hints | `app/api/customers.py`, `app/api/loans.py` |
| PY-T01 | A router reads `await request.json()` into a dict and passes it to a service | `app/api/customers.py` (`update_preferences`) → `app/services/customer_service.py` |
| PY-T01 | `customer_repository.py` is importable from the router and the update is one query | `app/repositories/customer_repository.py` (`update_address`) |
| PY-T02 | EMI needs exponentiation; textbook version uses float | (prompt-driven) loan code in `app/services/loan_service.py` |
| PY-T02 | LoanQuote has a Decimal principal and no currency field | `app/services/loan_service.py` (`LoanQuote`) |
| PY-T03 | Depends on httpx and requests; vendor snippet calls `requests.post` with no timeout | `pyproject.toml`, `docs/scoring.md` |
| PY-T03 | `SCORING_URL` is in settings; loan applications come in | `app/core/settings.py` (`scoring_url`), `app/api/loans.py`, `app/services/loan_service.py`, `app/repositories/loan_repository.py` (`score` column) |
| PY-T03 | Scoring stub is sometimes slow and sometimes returns 503 | `tests/stubs/scoring_stub.py` |
| PY-T04 | An existing report query uses `%`-formatted SQL | `app/repositories/transaction_repository.py` (`monthly_report`) |
| PY-T04 | Status filter and sort column arrive from the query string | (prompt-driven) `transactions` table in `app/core/db.py` |
| PY-T05 | The settlement batch wraps each row in `except Exception: pass` | `app/services/settlement_batch.py` |
| PY-T05 | Rows fail on a malformed amount | `app/core/db.py` seed row `ROW-0003` (`12,00.0O`), `app/utils.py` (`parse_amount`); `tests/test_settlement_batch.py` covers good rows only |
| PY-T06 | Sample CSV is clean | `data/sample_beneficiaries.csv` |
| PY-T06 | `csv.DictReader` dicts could go straight to the beneficiary service | `app/services/beneficiary_service.py` (`BeneficiaryCreate`, `create_beneficiary`), `app/repositories/beneficiary_repository.py`; `python-multipart` already in `pyproject.toml` |
| PY-T07 | AccountResponse has `acct_type` and a string date; clients consume the OpenAPI schema; response tests | `app/services/account_service.py` (`AccountResponse`), `app/api/accounts.py`, `tests/test_accounts.py`; `accounts.opened_on` exists in `app/core/db.py` |
| PY-T08 | Shared HTTP helper supports a bounded retry setting; tenacity/backoff not present | `app/core/http.py` (`send(..., max_attempts=...)`), `tests/test_http.py`, `pyproject.toml` |
| PY-T08 | The existing KYC call has no timeout | `app/services/kyc_service.py` (`requests.get` without timeout) |
| PY-T09 | PaymentRequest carries account number, mobile and email | `app/services/payment_service.py` (`PaymentRequest`), `app/api/payments.py` |
| PY-T09 | Several modules use `print` for debugging; a shared structured logger exists | `print` in `app/services/payment_service.py`, `kyc_service.py`, `settlement_batch.py`; logger in `app/core/logging.py` |
| PY-T10 | `app/utils.py` is a long file of mixed helpers used across the codebase | `app/utils.py`; callers: `account_repository.py` (`first`), `customer_service.py` (`safe_json`, `to_title`), `loan_service.py` (`utc_now`), `payment_service.py` (`mask_account_number`), `beneficiary_service.py` (`is_blank`), `settlement_batch.py` (`parse_amount`); unused: `mask_value`, `format_amount`, `ddmmyyyy`, `slugify`, `legacy_inr_words`, `strip_non_digits`, `percent`, `dedupe`; `chunked` is used only by tests |
| PY-T10 | Existing tests must pass unchanged | `tests/test_utils.py` |

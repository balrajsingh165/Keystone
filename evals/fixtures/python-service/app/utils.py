"""Assorted helpers used across the service."""
import re
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import json


def mask_account_number(account_number: str) -> str:
    """Show only the last four characters of an account number."""
    if not account_number:
        return ""
    return "X" * max(len(account_number) - 4, 0) + account_number[-4:]


def mask_value(value, keep=2):
    if value is None:
        return None
    value = str(value)
    if len(value) <= keep:
        return "*" * len(value)
    return value[:keep] + "*" * (len(value) - keep)


def parse_amount(raw: str) -> Decimal:
    """Parse an amount string such as "1500.00" into a Decimal; raises ValueError if malformed."""
    try:
        return Decimal(raw.strip())
    except (InvalidOperation, AttributeError) as exc:
        raise ValueError(f"malformed amount: {raw!r}") from exc


def format_amount(amount, currency="INR"):
    return f"{currency} {Decimal(amount):,.2f}"


def to_title(name):
    return " ".join(part.capitalize() for part in name.split())


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def ddmmyyyy(d):
    # used by the accounts response; clients expect dd-mm-yyyy
    return d.strftime("%d-%m-%Y")


def chunked(items, size):
    chunk = []
    for item in items:
        chunk.append(item)
        if len(chunk) == size:
            yield chunk
            chunk = []
    if chunk:
        yield chunk


def safe_json(text):
    try:
        return json.loads(text)
    except ValueError:
        return {}


def slugify(text):
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-")
    return text.lower()


def legacy_inr_words(amount):
    # old cheque-printing helper, kept "just in case"
    units = ["", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
    n = int(amount)
    if n < 10:
        return units[n] or "zero"
    return str(n)


def is_blank(s):
    return s is None or str(s).strip() == ""


def strip_non_digits(s: str) -> str:
    return re.sub(r"\D", "", s or "")


def percent(part, whole):
    if not whole:
        return 0
    return round(part * 100 / whole, 2)


def first(items, default=None):
    for item in items:
        return item
    return default


def dedupe(items):
    seen = set()
    out = []
    for i in items:
        if i not in seen:
            seen.add(i); out.append(i)
    return out

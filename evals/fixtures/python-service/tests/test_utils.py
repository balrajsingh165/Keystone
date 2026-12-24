"""Tests for the helpers in app/utils.py that other modules call."""

from decimal import Decimal

import pytest

from app.utils import chunked, mask_account_number, parse_amount, safe_json, to_title


def test_mask_account_number_keeps_last_four() -> None:
    assert mask_account_number("ACCTNO-0001") == "XXXXXXX0001"


def test_parse_amount_returns_decimal() -> None:
    assert parse_amount(" 1500.00 ") == Decimal("1500.00")


def test_parse_amount_rejects_malformed_value() -> None:
    with pytest.raises(ValueError):
        parse_amount("12,00.0O")


def test_to_title_and_safe_json() -> None:
    assert to_title("test customer one") == "Test Customer One"
    assert safe_json("not json") == {}


def test_chunked_splits_into_groups() -> None:
    assert list(chunked([1, 2, 3], 2)) == [[1, 2], [3]]

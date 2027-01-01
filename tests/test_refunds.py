"""Tests for refunds."""

import pytest

from orders.refunds import refund_amount


def test_refund_is_a_share_of_what_was_paid() -> None:
    assert refund_amount(1999, refund_percent=50) == 999


def test_refund_outside_range_is_refused() -> None:
    with pytest.raises(ValueError, match="refund_percent"):
        refund_amount(100, refund_percent=101)
    with pytest.raises(ValueError, match="negative"):
        refund_amount(-1, refund_percent=10)

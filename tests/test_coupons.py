"""Tests for coupons."""

import pytest

from orders.coupons import apply_coupon


def test_the_amount_never_goes_below_zero() -> None:
    assert apply_coupon(500, 200) == 300
    assert apply_coupon(100, 200) == 0


def test_negative_values_are_refused() -> None:
    with pytest.raises(ValueError, match="negative"):
        apply_coupon(-1, 0)

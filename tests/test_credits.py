"""Tests for credits."""

import pytest

from orders.credits import apply_credit


def test_the_amount_never_goes_below_zero() -> None:
    assert apply_credit(500, 200) == 300
    assert apply_credit(100, 200) == 0


def test_negative_values_are_refused() -> None:
    with pytest.raises(ValueError, match="negative"):
        apply_credit(-1, 0)

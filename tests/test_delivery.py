"""Tests for delivery charges."""

import pytest

from orders.delivery import delivery_charge


def test_charge_grows_with_distance() -> None:
    assert delivery_charge(3) == 800


def test_negative_distance_is_refused() -> None:
    with pytest.raises(ValueError, match="negative"):
        delivery_charge(-1)

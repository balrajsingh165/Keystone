"""Tests for order totals."""

import pytest

from orders.totals import MAX_LINES, Line, discounted_total, order_total


def test_total_adds_lines_and_tax() -> None:
    lines = [Line(unit_price_paise=1000, quantity=2), Line(unit_price_paise=250, quantity=4)]
    assert order_total(lines, tax_percent=18) == 3540


def test_an_empty_order_costs_nothing() -> None:
    assert order_total([], tax_percent=18) == 0


@pytest.mark.parametrize("line", [Line(-1, 1), Line(1, -1)])
def test_negative_values_are_refused(line: Line) -> None:
    with pytest.raises(ValueError, match="negative"):
        order_total([line], tax_percent=0)


def test_too_many_lines_are_refused() -> None:
    with pytest.raises(ValueError, match="at most"):
        order_total([Line(1, 1)] * (MAX_LINES + 1), tax_percent=0)


def test_tax_rate_outside_range_is_refused() -> None:
    with pytest.raises(ValueError, match="between 0 and 100"):
        order_total([], tax_percent=101)


def test_discount_is_taken_off_the_taxed_total() -> None:
    lines = [Line(unit_price_paise=1000, quantity=1)]
    assert discounted_total(lines, tax_percent=18, discount_percent=10) == 1062


def test_discount_outside_range_is_refused() -> None:
    with pytest.raises(ValueError, match="discount_percent"):
        discounted_total([], tax_percent=0, discount_percent=101)

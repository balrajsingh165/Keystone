"""Work out what an order costs, in whole paise so no rounding is lost."""

from __future__ import annotations

from dataclasses import dataclass

MAX_LINES = 500
PERCENT = 100


@dataclass(frozen=True)
class Line:
    """One line of an order: a unit price in paise and how many units."""

    unit_price_paise: int
    quantity: int


def order_total(lines: list[Line], tax_percent: int) -> int:
    """Return the order total in paise, tax included.

    Raises ValueError when a line has a negative price or quantity, when there are more
    than MAX_LINES lines, or when the tax rate is outside 0 to 100.
    """
    if len(lines) > MAX_LINES:
        raise ValueError(f"an order holds at most {MAX_LINES} lines")
    if not 0 <= tax_percent <= PERCENT:
        raise ValueError("tax_percent must be between 0 and 100")
    subtotal = 0
    for line in lines:
        if line.unit_price_paise < 0 or line.quantity < 0:
            raise ValueError("price and quantity cannot be negative")
        subtotal += line.unit_price_paise * line.quantity
    return subtotal + subtotal * tax_percent // PERCENT


def discounted_total(lines: list[Line], tax_percent: int, discount_percent: int) -> int:
    """Return the order total in paise after a percentage discount, tax included.

    The discount is taken off the taxed total and rounded down to a whole paise. Raises
    ValueError when the discount is outside 0 to 100, or for the reasons order_total gives.
    """
    if not 0 <= discount_percent <= PERCENT:
        raise ValueError("discount_percent must be between 0 and 100")
    total = order_total(lines, tax_percent)
    return total - total * discount_percent // PERCENT

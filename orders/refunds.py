"""Work out what a refund returns, in whole paise."""

from __future__ import annotations

PERCENT = 100


def refund_amount(paid_paise: int, refund_percent: int) -> int:
    """Return the refund in paise for a percentage of what was paid, rounded down.

    Raises ValueError when the amount paid is negative or the percentage is outside 0 to 100.
    """
    if paid_paise < 0:
        raise ValueError("paid_paise cannot be negative")
    if not 0 <= refund_percent <= PERCENT:
        raise ValueError("refund_percent must be between 0 and 100")
    return paid_paise * refund_percent // PERCENT

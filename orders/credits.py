"""Take store credit off an amount, in whole paise."""

from __future__ import annotations


def apply_credit(amount_paise: int, off_paise: int) -> int:
    """Return the amount left after taking ``off_paise`` away, never below zero.

    Raises ValueError when either value is negative.
    """
    if amount_paise < 0 or off_paise < 0:
        raise ValueError("amounts cannot be negative")
    return max(amount_paise - off_paise, 0)

"""Work out delivery charges, in whole paise."""

from __future__ import annotations

BASE_PAISE = 500
PER_KM_PAISE = 100


def delivery_charge(distance_km: int) -> int:
    """Return the delivery charge in paise for a distance in kilometres.

    Raises ValueError when the distance is negative.
    """
    if distance_km < 0:
        raise ValueError("distance_km cannot be negative")
    return BASE_PAISE + PER_KM_PAISE * distance_km

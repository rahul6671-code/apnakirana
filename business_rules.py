"""Business rules for the ApnaKirana demo prototype.

All values are illustrative prototype data, not live prices or settlements.
"""
from __future__ import annotations

from typing import Any

DELIVERY_FEES = {
    "Partner Kirana rider": ((1.0, 15), (2.0, 20), (3.0, 25)),
    "ApnaKirana rider": ((1.0, 19), (2.0, 29), (3.0, 35)),
}
PLATFORM_SHARE_PARTNER_RIDER = 5
MAX_DELIVERY_RADIUS_KM = 3.0


def delivery_fee(distance_km: float, rider_type: str) -> int:
    """Return the customer delivery fee for a distance band.

    Bands are inclusive at 1 km and 2 km. A distance above 3 km is rejected.
    """
    if rider_type not in DELIVERY_FEES:
        raise ValueError(f"Unknown rider type: {rider_type}")
    if distance_km <= 0 or distance_km > MAX_DELIVERY_RADIUS_KM:
        raise ValueError("Delivery distance must be greater than 0 and at most 3 km.")
    for upper_bound, fee in DELIVERY_FEES[rider_type]:
        if distance_km <= upper_bound:
            return fee
    raise ValueError("No delivery fee band found for this distance.")


def partner_rider_split(distance_km: float) -> dict[str, int | str | None]:
    """Split a Partner Kirana rider fee using the agreed fixed ₹5 platform share."""
    gross_fee = delivery_fee(distance_km, "Partner Kirana rider")
    platform_share = PLATFORM_SHARE_PARTNER_RIDER
    return {
        "gross_fee": gross_fee,
        "platform_share": platform_share,
        "store_or_rider_pool": gross_fee - platform_share,
        "note": "The Kirana store decides how its rider is paid from the remaining amount.",
    }


def order_total(items: list[dict[str, Any]], distance_km: float, rider_type: str) -> dict[str, int]:
    """Calculate the checkout amount from item snapshots and delivery fee."""
    subtotal = sum(int(item["price"]) * int(item["quantity"]) for item in items)
    fee = delivery_fee(distance_km, rider_type)
    return {"subtotal": subtotal, "delivery_fee": fee, "total": subtotal + fee}

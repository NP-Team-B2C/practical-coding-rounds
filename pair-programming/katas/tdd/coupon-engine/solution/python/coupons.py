"""Coupon engine: one possible result of the TDD kata (see test_coupons.py for the tests)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Item:
    sku: str
    price: int        # cents per unit
    quantity: int
    category: str


def _percent_of(amount, percent):
    return amount * percent // 100      # rounded down to a whole cent


def _parse(code):
    parts = code.split(":")
    try:
        if parts[0] == "PERCENT" and len(parts) == 2:
            return ("percent", int(parts[1]))
        if parts[0] == "FIXED" and len(parts) == 4 and parts[2] == "MIN":
            return ("fixed", int(parts[1]), int(parts[3]))
        if parts[0] == "CATEGORY" and len(parts) == 3:
            return ("category", parts[1], int(parts[2]))
        if parts[0] == "BOGO" and len(parts) == 2:
            return ("bogo", parts[1])
    except ValueError:
        pass
    raise ValueError(f"invalid coupon code: {code!r}")


def _line_total(item, coupons):
    units = item.quantity
    if ("bogo", item.sku) in coupons:
        units -= item.quantity // 2
    total = item.price * units
    for coupon in coupons:
        if coupon[0] == "category" and coupon[1] == item.category:
            total -= _percent_of(total, coupon[2])
    return total


def _cart_discount(subtotal, coupon):
    if coupon[0] == "percent":
        return _percent_of(subtotal, coupon[1])
    if coupon[0] == "fixed":
        return coupon[1] if subtotal >= coupon[2] else 0
    return 0


def cart_total(items, codes=()):
    coupons = [_parse(code) for code in codes]
    subtotal = sum(_line_total(item, coupons) for item in items)
    best = max((_cart_discount(subtotal, c) for c in coupons), default=0)
    return max(0, subtotal - best)

"""Loyalty points: refactored, plus the level 2 requirement (platinum tier, dining category)."""
from dataclasses import dataclass
from typing import Optional

CENTS_PER_DOLLAR = 100
WEEKEND = {"sat", "sun"}
POINTS_PER_DOLLAR = {"grocery": 2, "fuel": 3, "travel": 5, "dining": 4}  # other categories: 1


@dataclass(frozen=True)
class Tier:
    bonus_percent: int
    cap: Optional[int]             # None: no cap
    weekend_grocery_promo: bool


TIERS = {
    "basic": Tier(bonus_percent=0, cap=5_000, weekend_grocery_promo=False),
    "silver": Tier(bonus_percent=10, cap=10_000, weekend_grocery_promo=True),
    "gold": Tier(bonus_percent=25, cap=None, weekend_grocery_promo=True),
    "platinum": Tier(bonus_percent=50, cap=None, weekend_grocery_promo=True),
}


def base_points(category, amount):
    """Points per whole dollar for the category, ignoring the sign of the amount."""
    return abs(amount) // CENTS_PER_DOLLAR * POINTS_PER_DOLLAR.get(category, 1)


class LoyaltyCalculator:
    def points(self, timestamp, tier, category, amount, day):
        rules = TIERS.get(tier)
        if rules is None:
            return 0  # unknown tiers earn nothing (legacy behaviour, kept on purpose)
        points = base_points(category, amount)
        if amount < 0:
            return -points  # refunds: no promotion, bonus or cap
        if rules.weekend_grocery_promo and category == "grocery" and day in WEEKEND:
            points *= 2
        points += points * rules.bonus_percent // 100
        return points if rules.cap is None else min(points, rules.cap)

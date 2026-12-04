"""
P3 - Vegan burger launch: cannibalization and break-even volume
A burger chain plans a $5.00 vegan burger. Some buyers would otherwise have
bought the $7.00 regular burger, so not every vegan sale is new profit.
"""
import math

REGULAR = {"price": 7.00, "cost": 2.80}
VEGAN = {"price": 5.00, "cost": 2.60}
LAUNCH_COST = 15_000 + 5_000     # menu + marketing, staff training (one-time)
MONTHLY_FIXED = 500              # supplier minimum order fee
CANNIBALIZATION = 0.30           # share of vegan buyers who'd have bought a regular


def incremental_margin(cannibalization=CANNIBALIZATION):
    """Task 1: extra profit per vegan burger after lost regular sales."""
    vegan_margin = VEGAN["price"] - VEGAN["cost"]
    regular_margin = REGULAR["price"] - REGULAR["cost"]
    return vegan_margin - cannibalization * regular_margin


def breakeven_monthly_volume(months=12, cannibalization=CANNIBALIZATION):
    """Task 2: vegan burgers per month to recover launch + fixed costs
    within `months` months. Return math.inf if each burger loses money."""
    m = incremental_margin(cannibalization)
    if m <= 0:
        return math.inf
    return (LAUNCH_COST / months + MONTHLY_FIXED) / m


def breakeven_cannibalization():
    """Task 3: cannibalization rate at which a vegan burger adds $0."""
    return (VEGAN["price"] - VEGAN["cost"]) / (REGULAR["price"] - REGULAR["cost"])


def run_tests():
    assert math.isclose(incremental_margin(), 1.14)
    assert math.isclose(incremental_margin(0.0), 2.40)
    assert math.ceil(breakeven_monthly_volume()) == 1_901
    assert math.isclose(breakeven_cannibalization(), 2.40 / 4.20)
    assert breakeven_monthly_volume(cannibalization=0.60) == math.inf
    print("P3: all tests passed")
    for c in (0.0, 0.15, 0.30, 0.45):
        print(f"  cannibalization {c:.0%}: margin ${incremental_margin(c):.2f} -> "
              f"{breakeven_monthly_volume(cannibalization=c):,.0f} burgers/month")
    print(f"  break-even cannibalization: {breakeven_cannibalization():.0%}")


if __name__ == "__main__":
    import sys
    import traceback
    try:
        run_tests()
    except NotImplementedError:
        print("Not finished yet: fill in the TODOs, then run again.")
    except AssertionError:
        frame = traceback.extract_tb(sys.exc_info()[2])[-1]
        print(f"A check failed on line {frame.lineno}: {frame.line}")

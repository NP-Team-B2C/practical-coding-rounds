"""
P2 - Unit cost with step (capacity) costs: a bakery
Each oven bakes up to 400 loaves a day. More volume means more ovens.
"""
import math

PRICE = 3.50                 # $ per loaf
VARIABLE_COST = 0.90 + 0.15  # ingredients + packaging, $ per loaf
FIXED_DAILY = 300 + 400      # rent + core staff, $ per day
OVEN_CAPACITY = 400          # loaves per oven per day
OVEN_COST = 120              # $ per oven per day (lease + energy)


def ovens_needed(volume):
    """Task 1: ovens for a given daily volume (0 loaves -> 0 ovens)."""
    return math.ceil(volume / OVEN_CAPACITY) if volume > 0 else 0


def total_cost(volume):
    return FIXED_DAILY + ovens_needed(volume) * OVEN_COST + VARIABLE_COST * volume


def unit_cost(volume):
    """Task 2: average cost per loaf at this volume."""
    if volume <= 0:
        raise ValueError("volume must be positive")
    return total_cost(volume) / volume


def profit(volume, price=PRICE):
    return price * volume - total_cost(volume)


def breakeven_volume(price=PRICE, max_volume=5_000):
    """Task 3: smallest daily volume with profit >= 0 (None if never).
    Step costs make profit jump, so search instead of using one formula."""
    for v in range(1, max_volume + 1):
        if profit(v, price) >= 0:
            return v
    return None


def cheapest_volume(max_volume=2_000):
    """Task 4: volume (1..max_volume) with the lowest unit cost."""
    return min(range(1, max_volume + 1), key=unit_cost)


def run_tests():
    assert ovens_needed(400) == 1 and ovens_needed(401) == 2
    assert math.isclose(unit_cost(400), 3.10)
    assert math.isclose(unit_cost(800), 2.225)
    assert unit_cost(401) > unit_cost(400)            # the "sawtooth"
    assert breakeven_volume() == 335
    assert cheapest_volume() == 2_000
    assert math.isclose(round(unit_cost(600), 4), 2.6167)
    print("P2: all tests passed")
    for v in (100, 335, 400, 401, 800, 1200, 2000):
        print(f"  {v:>5} loaves/day: unit cost ${unit_cost(v):.3f}  profit ${profit(v):,.2f}")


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

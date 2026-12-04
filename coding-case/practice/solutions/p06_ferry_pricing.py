"""
P6 - Ferry pricing with two capacity limits (grid-search optimization)
A ferry carries up to 60 cars and 300 people per trip. Car occupants (1.8 per
car on average) use passenger capacity too. Find the profit-maximizing prices.
"""
import math

CAR_SLOTS, PEOPLE = 60, 300
OCCUPANTS_PER_CAR = 1.8
TRIP_COST, COST_PER_CAR, COST_PER_PERSON = 1_500.0, 2.0, 0.50
CURRENT = (30.0, 8.0)                       # (car price, walk-on price)


def demand(car_price, walk_price, boost=1.0):
    """Linear demand per trip (before capacity limits)."""
    cars = max(0.0, 90 - 1.5 * car_price) * boost
    walk_ons = max(0.0, 500 - 25 * walk_price) * boost
    return cars, walk_ons


def trip_profit(car_price, walk_price, boost=1.0):
    """Task 1: profit per trip. Cars are limited by deck slots; walk-ons by
    the people capacity LEFT after car occupants board."""
    want_cars, want_walk = demand(car_price, walk_price, boost)
    cars = min(want_cars, CAR_SLOTS)
    occupants = cars * OCCUPANTS_PER_CAR
    walk_ons = min(want_walk, PEOPLE - occupants)
    revenue = cars * car_price + walk_ons * walk_price
    cost = TRIP_COST + COST_PER_CAR * cars + COST_PER_PERSON * (occupants + walk_ons)
    return revenue - cost


def best_prices(boost=1.0, car_range=(10, 60, 1.0), walk_range=(2, 20, 0.5)):
    """Task 2: grid search. Returns (car_price, walk_price, profit)."""
    def frange(lo, hi, step):
        n = int(round((hi - lo) / step))
        return [lo + i * step for i in range(n + 1)]
    best = None
    for cp in frange(*car_range):
        for wp in frange(*walk_range):
            p = trip_profit(cp, wp, boost)
            if best is None or p > best[2]:
                best = (cp, wp, p)
    return best


def run_tests():
    assert math.isclose(trip_profit(*CURRENT), 1_362.0)     # capacity turns people away
    cp, wp, p = best_prices()
    assert (cp, wp) == (33.0, 11.0) and math.isclose(p, 2_081.55)
    wcp, wwp, wp_profit = best_prices(boost=1.3)
    assert (wcp, wwp) == (35.0, 13.5) and wp_profit > p
    print("P6: all tests passed")
    cars, walk = demand(*CURRENT)
    room = PEOPLE - min(cars, CAR_SLOTS) * OCCUPANTS_PER_CAR
    print(f"  current ${CURRENT[0]:.0f}/${CURRENT[1]:.0f}: ${trip_profit(*CURRENT):,.1f}/trip"
          f" (walk-on demand {walk:.0f}, room for {room:.0f})")
    print(f"  weekday best ${cp:.0f}/${wp:.2f}: ${p:,.1f}/trip")
    print(f"  weekend (+30% demand) best ${wcp:.0f}/${wwp:.2f}: ${wp_profit:,.1f}/trip")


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

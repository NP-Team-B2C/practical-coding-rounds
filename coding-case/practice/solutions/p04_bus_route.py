"""
P4 - Bus route profitability: test the levers with code
A city-to-city route runs 20 one-way trips a day. Which change helps most?
"""
import math

FARE = 25.00
SEATS = 55
COST_PER_TRIP = 180 + 220 + 40 + 60      # driver, fuel, tolls, maintenance
DAILY_OVERHEAD = 2_000                   # terminal, admin
TRIPS = ([{"slot": "peak", "riders": r} for r in (48, 52, 50, 46, 44, 50)] +
         [{"slot": "shoulder", "riders": r} for r in (30, 28, 26, 25, 27, 29, 24, 26, 28, 27)] +
         [{"slot": "late", "riders": r} for r in (14, 12, 16, 18)])


def daily_profit(trips, fares=None):
    """Task 1: profit for a list of trips. fares maps slot -> fare (default FARE).
    Raise ValueError if any trip exceeds the seat capacity."""
    fares = fares or {}
    revenue = 0.0
    for t in trips:
        if t["riders"] > SEATS:
            raise ValueError(f"over capacity: {t}")
        revenue += t["riders"] * fares.get(t["slot"], FARE)
    return revenue - COST_PER_TRIP * len(trips) - DAILY_OVERHEAD


def breakeven_riders_per_trip(n_trips=len(TRIPS), fare=FARE):
    """Task 2: average riders per trip needed to cover all costs."""
    return (COST_PER_TRIP + DAILY_OVERHEAD / n_trips) / fare


def raise_fare(trips, increase, elasticity=-1.2):
    """Lever A: everyone pays FARE + increase; riders change by
    elasticity x (% price change). Returns (new trips, fares)."""
    pct = increase / FARE
    factor = 1 + elasticity * pct
    new = [{**t, "riders": t["riders"] * factor} for t in trips]
    return new, {slot: FARE + increase for slot in ("peak", "shoulder", "late")}


def cut_late_trips(trips, keep_share=0.5):
    """Lever B: drop all 'late' trips; keep_share of their riders move onto
    the shoulder trips (spread evenly). Returns new trips."""
    late = [t for t in trips if t["slot"] == "late"]
    rest = [dict(t) for t in trips if t["slot"] != "late"]
    moved = keep_share * sum(t["riders"] for t in late)
    shoulder = [t for t in rest if t["slot"] == "shoulder"]
    for t in shoulder:
        t["riders"] += moved / len(shoulder)
    return rest


def peak_pricing(trips, peak_fare=30.0, peak_rider_change=-0.10):
    """Lever C: charge more at peak; peak ridership changes by the given %."""
    new = [{**t, "riders": t["riders"] * (1 + peak_rider_change)}
           if t["slot"] == "peak" else dict(t) for t in trips]
    return new, {"peak": peak_fare}


def run_tests():
    assert math.isclose(daily_profit(TRIPS), 3_500)
    assert math.isclose(breakeven_riders_per_trip(), 24.0)
    a_trips, a_fares = raise_fare(TRIPS, 3.0)
    b_trips = cut_late_trips(TRIPS)
    c_trips, c_fares = peak_pricing(TRIPS)
    bc_trips, bc_fares = peak_pricing(cut_late_trips(TRIPS))
    results = {"today": daily_profit(TRIPS),
               "A: fare +$3": daily_profit(a_trips, a_fares),
               "B: cut late trips": daily_profit(b_trips),
               "C: peak pricing": daily_profit(c_trips, c_fares),
               "B + C": daily_profit(bc_trips, bc_fares)}
    assert math.isclose(results["B: cut late trips"], 4_750)
    assert math.isclose(results["B + C"], 5_330)
    assert max(results, key=results.get) == "B + C"
    print("P4: all tests passed")
    for k, v in results.items():
        print(f"  {k:<18} ${v:>8,.0f}/day")
    print(f"  break-even with 16 trips: {breakeven_riders_per_trip(16):.1f} riders/trip")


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

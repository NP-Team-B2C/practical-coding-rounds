"""
P5 - Yoga studio "first month free": expected value with retention
Is a free first month worth it? It brings more people in, but they may stay
for less time. Compare the value of one month's cohort of new members.
"""
import math

PRICE, VARIABLE = 120.0, 20.0        # $ per member per month
CONTRIBUTION = PRICE - VARIABLE      # $100

TODAY = {"visitors": 200, "paid_conversion": 0.25, "monthly_churn": 0.08}
PROMO = {"visitors": 320, "free_month_takeup": 0.60, "stay_after_free": 0.35,
         "monthly_churn": 0.10}


def lifetime_value(contribution, churn, horizon=None):
    """Task 1: expected contribution of one paying member.
    Month 1 is paid; each later month the member stays with prob (1 - churn).
    horizon=None means no cap (geometric series -> contribution / churn)."""
    if horizon is None:
        return contribution / churn
    return sum(contribution * (1 - churn) ** t for t in range(horizon))


def cohort_value_today():
    """Task 2: value of one month of new members without the promotion."""
    members = TODAY["visitors"] * TODAY["paid_conversion"]
    return members * lifetime_value(CONTRIBUTION, TODAY["monthly_churn"])


def cohort_value_promo(stay_after_free=None, churn=None):
    """Task 3: value with the promotion. Free-month members cost VARIABLE
    for that month and pay nothing; some then become paying members."""
    stay = PROMO["stay_after_free"] if stay_after_free is None else stay_after_free
    churn = PROMO["monthly_churn"] if churn is None else churn
    trials = PROMO["visitors"] * PROMO["free_month_takeup"]
    free_month_cost = trials * VARIABLE
    payers = trials * stay
    return payers * lifetime_value(CONTRIBUTION, churn) - free_month_cost


def breakeven_stay_rate():
    """Task 4: share of free-month members who must convert to paid for the
    promo to match today's cohort value."""
    trials = PROMO["visitors"] * PROMO["free_month_takeup"]
    needed = cohort_value_today() + trials * VARIABLE
    return needed / (trials * lifetime_value(CONTRIBUTION, PROMO["monthly_churn"]))


def run_tests():
    assert math.isclose(lifetime_value(100, 0.08), 1_250)
    assert math.isclose(lifetime_value(100, 0.5, horizon=2), 150)
    assert math.isclose(cohort_value_today(), 62_500)
    assert math.isclose(cohort_value_promo(), 63_360)
    assert math.isclose(round(breakeven_stay_rate(), 4), 0.3455)
    assert cohort_value_promo(churn=0.12) < cohort_value_today()
    print("P5: all tests passed")
    print(f"  today ${cohort_value_today():,.0f}  promo ${cohort_value_promo():,.0f}"
          f"  break-even stay rate {breakeven_stay_rate():.1%}")
    for churn in (0.08, 0.10, 0.12):
        print(f"  promo members churn {churn:.0%}/month -> ${cohort_value_promo(churn=churn):,.0f}")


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

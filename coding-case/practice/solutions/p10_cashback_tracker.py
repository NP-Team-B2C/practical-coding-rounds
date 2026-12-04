"""
P10 - Cash-back tracker with dictionaries (build it level by level)
Level 1  record purchases and earn cash back by category
Level 2  dining earns 3% only on the first $1,500 of dining per quarter, then 1%
Level 3  refunds reverse exactly the cash back that purchase earned
Level 4  redeem cash back in $25 steps, never more than the balance
Money is kept in integer cents so totals never drift.
"""
from datetime import date

RATES = {"dining": 3, "grocery": 2}       # percent; everything else earns 1%
BASE_RATE = 1
DINING_CAP_CENTS = 1_500_00               # per user per calendar quarter


def cents(dollars):
    return int(round(dollars * 100))


def pct_of(amount_cents, pct):
    """Cash back in cents, rounded half up."""
    return (amount_cents * pct + 50) // 100


class CashbackTracker:
    def __init__(self):
        self.balance_cents = {}          # user -> cents available
        self.purchases = {}              # purchase_id -> details
        self.dining_used = {}            # (user, year, quarter) -> cents at 3%

    def record_purchase(self, purchase_id, user, category, amount, day):
        """Levels 1-2: returns the cash back earned, in dollars."""
        if purchase_id in self.purchases:
            raise ValueError("duplicate purchase id")
        amt = cents(amount)
        bonus_part, earned = 0, 0
        if category == "dining":
            key = (user, day.year, (day.month - 1) // 3 + 1)
            room = max(0, DINING_CAP_CENTS - self.dining_used.get(key, 0))
            bonus_part = min(amt, room)
            self.dining_used[key] = self.dining_used.get(key, 0) + bonus_part
            earned = pct_of(bonus_part, RATES["dining"]) + pct_of(amt - bonus_part, BASE_RATE)
        else:
            earned = pct_of(amt, RATES.get(category, BASE_RATE))
        self.balance_cents[user] = self.balance_cents.get(user, 0) + earned
        self.purchases[purchase_id] = {"user": user, "category": category, "day": day,
                                       "earned": earned, "bonus_part": bonus_part,
                                       "refunded": False}
        return earned / 100

    def refund(self, purchase_id):
        """Level 3: reverse the cash back of one purchase; returns dollars reversed."""
        p = self.purchases.get(purchase_id)
        if p is None or p["refunded"]:
            raise ValueError("unknown or already refunded purchase")
        p["refunded"] = True
        self.balance_cents[p["user"]] -= p["earned"]
        if p["bonus_part"]:
            key = (p["user"], p["day"].year, (p["day"].month - 1) // 3 + 1)
            self.dining_used[key] -= p["bonus_part"]     # give the cap room back
        return p["earned"] / 100

    def redeem(self, user, amount):
        """Level 4: amount must be a positive multiple of $25 and <= balance."""
        amt = cents(amount)
        if amt <= 0 or amt % 2_500 != 0:
            raise ValueError("redeem in $25 steps")
        if amt > self.balance_cents.get(user, 0):
            raise ValueError("not enough cash back")
        self.balance_cents[user] -= amt
        return self.balance(user)

    def balance(self, user):
        return self.balance_cents.get(user, 0) / 100


def run_tests():
    t = CashbackTracker()
    # Level 1
    assert t.record_purchase("p1", "ana", "grocery", 100.00, date(2026, 1, 5)) == 2.00
    assert t.record_purchase("p2", "ana", "fuel", 40.00, date(2026, 1, 6)) == 0.40
    assert t.balance("ana") == 2.40
    # Level 2: $1,400 + $300 dining in Q1 -> 3% on $1,500, 1% on $200
    t.record_purchase("p3", "ana", "dining", 1_400.00, date(2026, 2, 1))
    assert t.record_purchase("p4", "ana", "dining", 300.00, date(2026, 3, 1)) == 5.00
    assert t.record_purchase("p5", "ana", "dining", 100.00, date(2026, 4, 2)) == 3.00  # new quarter
    assert t.balance("ana") == 2.40 + 42.00 + 5.00 + 3.00
    # Level 3: refund p3 reverses $42 and frees cap room
    assert t.refund("p3") == 42.00
    assert t.record_purchase("p6", "ana", "dining", 200.00, date(2026, 3, 20)) == 6.00
    try:
        t.refund("p3")
        raise AssertionError("double refund allowed")
    except ValueError:
        pass
    # Level 4
    t.record_purchase("p7", "ben", "grocery", 2_500.00, date(2026, 5, 1))  # $50
    assert t.redeem("ben", 25) == 25.00
    for bad in (10, 50):
        try:
            t.redeem("ben", bad)
            raise AssertionError("bad redeem allowed")
        except ValueError:
            pass
    print("P10: all tests passed")
    print(f"  ana ${t.balance('ana'):.2f}   ben ${t.balance('ben'):.2f}")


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

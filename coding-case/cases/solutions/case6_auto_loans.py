"""
Case 6 - Auto loan applications: expected loss, break-even APR and choosing
which loans to fund with a limited budget.
---------------------------------------------------------------------------
Illustrative numbers for practice (one-year view). Standard library only.
"""
import csv
import io

TIERS = {               # PD = chance of default in the year, LGD = share lost if it does
    "A": {"pd": 0.010, "lgd": 0.45},
    "B": {"pd": 0.025, "lgd": 0.50},
    "C": {"pd": 0.060, "lgd": 0.55},
    "D": {"pd": 0.120, "lgd": 0.60},
}
COST_OF_FUNDS = 0.045   # what the bank pays for the money it lends
SERVICING = 150.0       # $ per loan per year
BUDGET = 150_000        # $ we can fund in this batch

APPLICATIONS_CSV = """app_id,dealer,tier,amount,apr
L01,D-North,A,32000,0.0699
L02,D-North,B,24000,0.0899
L03,D-East,C,18000,0.1299
L04,D-East,D,15000,0.1490
L05,D-West,D,12000,0.1190
L06,D-West,A,40000,0.0599
L07,D-South,B,28000,699
L08,D-South,C,22000,0.1399
L09,D-North,,20000,0.0999
L10,D-East,B,0,0.0899
L11,D-West,C,26000,0.1199
L12,D-South,A,35000,0.0649
L03,D-East,C,18000,0.1299
L13,D-North,D,9000,0.1690
L14,D-East,B,16000,0.0949
"""


def parse_apr(raw):
    """Accept 0.0699, 6.99 or 699 (basis points) and return 0.0699."""
    x = float(raw)
    if x >= 100:        # basis points
        return x / 10_000
    if x >= 1:          # percent
        return x / 100
    return x


def load_applications(text):
    apps, issues, seen = [], [], set()
    for r in csv.DictReader(io.StringIO(text)):
        aid = r["app_id"]
        if aid in seen:
            issues.append(f"{aid}: duplicate submission dropped")
            continue
        seen.add(aid)
        if r["tier"] not in TIERS:
            issues.append(f"{aid}: no risk tier -> send back to underwriting")
            continue
        amount = float(r["amount"])
        if amount <= 0:
            issues.append(f"{aid}: amount {amount:,.0f} is invalid")
            continue
        apr = parse_apr(r["apr"])
        if apr != float(r["apr"]):
            issues.append(f"{aid}: apr {r['apr']} read as {apr:.4f}")
        apps.append({"id": aid, "dealer": r["dealer"], "tier": r["tier"],
                     "amount": amount, "apr": apr})
    return apps, issues


def expected_loss_rate(tier, tiers=TIERS):
    return tiers[tier]["pd"] * tiers[tier]["lgd"]          # EL = PD x LGD


def expected_profit(app, tiers=TIERS, dealer_fee=0.0):
    """Expected one-year profit = interest - funding - expected loss - costs."""
    a = app["amount"]
    interest = a * app["apr"]
    funding = a * COST_OF_FUNDS
    loss = a * expected_loss_rate(app["tier"], tiers)
    return interest - funding - loss - SERVICING - a * dealer_fee


def breakeven_apr(app, tiers=TIERS, dealer_fee=0.0):
    """APR at which expected profit is exactly zero."""
    a = app["amount"]
    return COST_OF_FUNDS + expected_loss_rate(app["tier"], tiers) + SERVICING / a + dealer_fee


def weighted_apr(apps):
    """Portfolio APR weighted by dollars lent (NOT a simple average)."""
    return sum(a["apr"] * a["amount"] for a in apps) / sum(a["amount"] for a in apps)


def greedy_select(apps, budget, profit_fn=expected_profit):
    """Highest return per dollar first. Fast, but can leave money on the table."""
    ranked = sorted((a for a in apps if profit_fn(a) > 0),
                    key=lambda a: profit_fn(a) / a["amount"], reverse=True)
    chosen, spent = [], 0
    for a in ranked:
        if spent + a["amount"] <= budget:
            chosen.append(a)
            spent += a["amount"]
    return chosen


def optimal_select(apps, budget, profit_fn=expected_profit, unit=1_000):
    """0/1 knapsack by dynamic programming over budget in $1,000 steps.
    Time O(n x budget/unit): here 12 x 150 = 1,800 steps."""
    items = [a for a in apps if profit_fn(a) > 0]
    cap = int(budget // unit)
    best = [0.0] * (cap + 1)                       # best[c] = max profit using c units
    keep = [[False] * (cap + 1) for _ in items]
    for i, a in enumerate(items):
        w, v = int(a["amount"] // unit), profit_fn(a)
        for c in range(cap, w - 1, -1):            # go backwards: each loan used once
            if best[c - w] + v > best[c]:
                best[c] = best[c - w] + v
                keep[i][c] = True
    chosen, c = [], cap                            # walk back to recover the choice
    for i in range(len(items) - 1, -1, -1):
        if keep[i][c]:
            chosen.append(items[i])
            c -= int(items[i]["amount"] // unit)
    return list(reversed(chosen))


def summary(chosen, profit_fn=expected_profit):
    return (sum(profit_fn(a) for a in chosen), sum(a["amount"] for a in chosen),
            ", ".join(a["id"] for a in chosen))


def main():
    print("=== Load + clean applications ===")
    apps, issues = load_applications(APPLICATIONS_CSV)
    for line in issues:
        print(" ", line)
    print(f"  usable applications: {len(apps)}")

    print("\n=== Expected profit and break-even APR per loan ===")
    print(f"  {'id':<4}{'tier':>5}{'amount':>9}{'APR':>8}{'break-even':>12}{'E[profit]':>11}{'ROA':>8}")
    for a in apps:
        p = expected_profit(a)
        print(f"  {a['id']:<4}{a['tier']:>5}{a['amount']:>9,.0f}{a['apr']:>8.2%}"
              f"{breakeven_apr(a):>12.2%}{p:>11,.2f}{p / a['amount']:>8.2%}")

    simple = sum(a["apr"] for a in apps) / len(apps)
    print(f"\n  simple average APR {simple:.2%} vs dollar-weighted APR {weighted_apr(apps):.2%}")

    print(f"\n=== Fund the best loans with a ${BUDGET:,} budget ===")
    for label, fn in (("greedy by ROA", greedy_select), ("optimal (DP)", optimal_select)):
        profit, used, ids = summary(fn(apps, BUDGET))
        print(f"  {label:<14} E[profit] ${profit:,.2f}, ${used:,.0f} used")
        print(f"  {'':<14} {ids}")

    print("\n=== New info: tier C default rate revised from 6% to 9% ===")
    revised = {**TIERS, "C": {"pd": 0.090, "lgd": 0.55}}
    fn = lambda a: expected_profit(a, revised)
    for a in apps:
        if a["tier"] == "C":
            print(f"  {a['id']}: E[profit] ${expected_profit(a):,.2f} -> ${fn(a):,.2f};"
                  f" break-even APR {breakeven_apr(a, revised):.2%}")
    profit, used, ids = summary(optimal_select(apps, BUDGET, fn), fn)
    print(f"  re-optimized: E[profit] ${profit:,.2f}, ${used:,.0f} used")
    print(f"                {ids}")

    print("\n=== New info: dealers are paid 1.5% of the amount on every funded loan ===")
    fee = lambda a: expected_profit(a, dealer_fee=0.015)
    negative = [a["id"] for a in apps if fee(a) <= 0]
    print(f"  loans now below break-even: {', '.join(negative)}")
    profit, used, ids = summary(optimal_select(apps, BUDGET, fee), fee)
    print(f"  re-optimized: E[profit] ${profit:,.2f}, ${used:,.0f} used")
    print(f"                {ids}")


# ---------------------------------------------------------------- self-check
def _run_checks(title, checks):
    print(f"{title} self-check")
    passed = 0
    for name, fn in checks:
        try:
            ok = bool(fn())
            print(f"  {'PASS' if ok else 'FAIL'}  {name}")
            passed += ok
        except NotImplementedError:
            print(f"  TODO  {name}")
        except Exception as exc:                      # show the error, keep going
            print(f"  ERROR {name}: {exc!r}")
    print(f"  {passed}/{len(checks)} checks passed")

def self_check():
    import math
    apps = lambda: load_applications(APPLICATIONS_CSV)[0]
    by_id = lambda i: {a["id"]: a for a in apps()}[i]
    _run_checks("Case 6", [
        ("APR parsing (0.0699 / 6.99 / 699)",
         lambda: all(math.isclose(parse_apr(x), 0.0699) for x in ("0.0699", "6.99", "699"))),
        ("cleaning keeps 12 applications", lambda: len(apps()) == 12),
        ("expected profit of L08 = $1,211.80", lambda: math.isclose(expected_profit(by_id("L08")), 1211.80)),
        ("break-even APR of L05 = 12.95%", lambda: math.isclose(round(breakeven_apr(by_id("L05")), 4), 0.1295)),
        ("dollar-weighted APR = 9.48%", lambda: math.isclose(round(weighted_apr(apps()), 4), 0.0948)),
        ("greedy = $4,659.40", lambda: math.isclose(summary(greedy_select(apps(), BUDGET))[0], 4659.40)),
        ("optimal = $4,832.20", lambda: math.isclose(summary(optimal_select(apps(), BUDGET))[0], 4832.20)),
    ])

if __name__ == "__main__":
    import sys
    self_check() if "--check" in sys.argv else main()

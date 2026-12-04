"""
Case 3 - Cashback rewards redesign: account profitability with messy data
-------------------------------------------------------------------------
Illustrative numbers for practice. Standard library only.
"""
import csv
import io
from collections import Counter, defaultdict

RAW_CSV = """account_id,segment,spend_dining,spend_grocery,spend_other,revolving_balance,apr
A1001,transactor,3090,4420,18730,0,0.2499
A1002,transactor,3180,2370,12680,0,
A1003,transactor,2480,4150,10760,0,0.2299
A1004,transactor,3350,5030,11350,0,0.2699
A1005,transactor,5010,5830,15550,0,0.2299
A1006,transactor,5240,4750,10460,0,0.2299
A1007,transactor,2560,4250,14640,0,0.2499
A1008,transactor,4050,4030,13990,0,0.2499
A1009,transactor,5020,8140,15750,0,0.2699
A1010,transactor,5120,4070,21560,0,0.2499
A1011,transactor,5020,7590,13290,0,0.2699
A1012,transactor,4480,3030,9610,0,0.2499
A1013,transactor,6080,841000,15200,0,0.2499
A1014,transactor,4220,5400,16550,0,0.2499
A1015,mixed,3320,3290,8410,1960,0.2499
A1016,mixed,1960,2740,5840,1080,0.2699
A1017,mixed,4250,3330,9740,1170,0.2699
A1018,mixed,2490,3040,10460,850,0.2699
TEST-9999,transactor,0,0,125000,0,0.2499
A1019,,1990,2650,4960,1760,0.2899
A1020,mixed,2180,3470,9250,2350,0.2699
A1021,mixed,2280,2320,5650,1720,0.2899
A1022,MIXED,3100,3390,10590,1170,0.2499
A1023,mixed,1180,1850,6780,990,0.2899
A1024,revolver,2220,1480,5380,4540,29.99
A1025,revolver,2020,1860,4290,6440,0.2699
A1026,revolver,1140,1480,3080,6000,0.2999
A1027,revolver,1260,960,4540,3010,0.2999
A1028,revolver,1460,1110,4010,3710,0.2699
A1029, Revolver,1250,1570,3970,5440,0.2699
A1030,revolver,1410,1410,3150,6690,0.2699
A1031,mixed,0,310,-120,400,0.2699
A1007,transactor,2560,4250,14640,0,0.2499
"""

CATEGORIES = ("dining", "grocery", "other")
INTERCHANGE = 0.020            # bank earns 2.0% of purchase volume
COST_OF_FUNDS = 0.040          # on revolving balances
LOSS_RATE = {"transactor": 0.01, "mixed": 0.04, "revolver": 0.08}  # of balance
OPEX = 50.0                    # servicing cost per account per year
DEFAULT_APR = 0.2499           # product's standard APR (used only if missing)

CURRENT = {"dining": 0.015, "grocery": 0.015, "other": 0.015}
OPTION_A = {"dining": 0.020, "grocery": 0.020, "other": 0.020}
OPTION_B = {"dining": 0.030, "grocery": 0.030, "other": 0.010}

# Spend response by option (revealed by the interviewer as "new information")
LIFT = {"current": {},
        "A": {"dining": 0.08, "grocery": 0.08, "other": 0.08},
        "B": {"dining": 0.20, "grocery": 0.20, "other": -0.05}}


# ---------------------------------------------------------------- data quality
def load_rows(text):
    return list(csv.DictReader(io.StringIO(text)))


def profile(rows):
    """Count data-quality issues BEFORE computing anything."""
    issues = Counter()
    ids = Counter(r["account_id"] for r in rows)
    issues["duplicate ids"] = sum(n - 1 for n in ids.values() if n > 1)
    for r in rows:
        if r["account_id"].upper().startswith("TEST"):
            issues["test accounts"] += 1
        seg = r["segment"].strip().lower()
        if seg == "":
            issues["missing segment"] += 1
        elif seg != r["segment"]:
            issues["messy segment label"] += 1
        if r["apr"] == "":
            issues["missing apr"] += 1
        elif float(r["apr"]) > 1:
            issues["apr given as percent"] += 1
        for c in CATEGORIES:
            v = float(r[f"spend_{c}"])
            if v < 0:
                issues["negative spend"] += 1
            if v > 250_000:
                issues["implausible spend"] += 1
    return issues


def infer_segment(balance):
    """Rule agreed with the interviewer for rows with no segment."""
    if balance == 0:
        return "transactor"
    return "mixed" if balance <= 2_500 else "revolver"


def clean(rows, max_category_spend=250_000):
    """Return (clean accounts, log of what was changed or dropped)."""
    accounts, log, seen = [], [], set()
    for r in rows:
        aid = r["account_id"].strip()
        if aid.upper().startswith("TEST"):
            log.append(f"{aid}: dropped (test account)")
            continue
        if aid in seen:
            log.append(f"{aid}: dropped (duplicate row)")
            continue
        seen.add(aid)

        spend = {c: float(r[f"spend_{c}"]) for c in CATEGORIES}
        if any(v > max_category_spend for v in spend.values()):
            log.append(f"{aid}: dropped (implausible spend, flag to data owner)")
            continue
        for c, v in spend.items():
            if v < 0:
                log.append(f"{aid}: {c} spend {v:,.0f} -> 0 (net refunds)")
                spend[c] = 0.0

        balance = float(r["revolving_balance"])
        segment = r["segment"].strip().lower()
        if segment == "":
            segment = infer_segment(balance)
            log.append(f"{aid}: segment inferred as '{segment}'")

        if r["apr"] == "":
            apr = DEFAULT_APR
            log.append(f"{aid}: apr missing -> default {DEFAULT_APR}")
        else:
            apr = float(r["apr"])
            if apr > 1:
                log.append(f"{aid}: apr {apr} -> {apr / 100:.4f} (was a percent)")
                apr /= 100

        accounts.append({"id": aid, "segment": segment, "spend": spend,
                         "balance": balance, "apr": apr})
    return accounts, log


# ---------------------------------------------------------------- economics
def rewards_cost(spend, rates, cap=None):
    """Cashback paid. cap = (categories, annual spend cap, rate after cap)."""
    if cap is None:
        return sum(rates[c] * spend[c] for c in CATEGORIES)
    capped_cats, cap_amount, rate_after = cap
    capped_spend = sum(spend[c] for c in capped_cats)
    first = min(capped_spend, cap_amount)                 # combined, not per category
    cost = first * rates[capped_cats[0]] + (capped_spend - first) * rate_after
    cost += sum(rates[c] * spend[c] for c in CATEGORIES if c not in capped_cats)
    return cost


def account_pnl(acct, rates, lift=None, cap=None):
    """Annual P&L of one account under a rewards design."""
    lift = lift or {}
    spend = {c: acct["spend"][c] * (1 + lift.get(c, 0.0)) for c in CATEGORIES}
    volume = sum(spend.values())
    interchange = INTERCHANGE * volume
    rewards = rewards_cost(spend, rates, cap)
    interest = acct["apr"] * acct["balance"]
    losses = LOSS_RATE[acct["segment"]] * acct["balance"]
    funding = COST_OF_FUNDS * acct["balance"]
    profit = interchange + interest - rewards - losses - funding - OPEX
    return {"interchange": interchange, "interest": interest, "rewards": rewards,
            "losses": losses, "funding": funding, "opex": OPEX, "profit": profit}


def by_segment(accounts, rates, lift=None, cap=None):
    """Average profit per account, by segment and overall."""
    totals, counts = defaultdict(float), Counter()
    for a in accounts:
        totals[a["segment"]] += account_pnl(a, rates, lift, cap)["profit"]
        counts[a["segment"]] += 1
    seg_avg = {s: totals[s] / counts[s] for s in counts}
    overall = sum(totals.values()) / sum(counts.values())      # weighted by count
    return seg_avg, overall, counts


def rewards_cost_BUGGY(spend, rates, cap):
    capped_cats, cap_amount, rate_after = cap
    cost = 0
    for c in CATEGORIES:
        if c in capped_cats:
            first = min(spend[c], cap_amount)          # cap applied per category
            cost += first * rates[c] + (spend[c] - first) * rate_after
        else:
            cost += rates[c] * spend[c]
    return cost


def breakeven_extra_accounts(profit_today, profit_new, book_size):
    """Extra accounts (retained or acquired) per year needed so the new design
    earns as much as today. Each extra account earns profit_new per year."""
    if profit_new <= 0:
        return None                              # extra accounts lose money too
    shortfall = (profit_today - profit_new) * book_size
    return max(0.0, shortfall / profit_new)


def dg_share(acct):
    s = acct["spend"]
    return (s["dining"] + s["grocery"]) / max(1.0, sum(s.values()))


CAP = (("dining", "grocery"), 6_000, 0.010)
SCENARIOS = [("Current 1.5%", CURRENT, "current", None),
             ("A: 2% flat", OPTION_A, "A", None),
             ("B: 3%/1%", OPTION_B, "B", None),
             ("B + $6k cap", OPTION_B, "B", CAP)]


def main():
    rows = load_rows(RAW_CSV)
    print("=== Data-quality profile ===")
    print(f"raw rows: {len(rows)}")
    for issue, n in profile(rows).items():
        if n:
            print(f"  {issue:<22} {n}")

    print("\n=== Cleaning log ===")
    accounts, log = clean(rows)
    for line in log:
        print(" ", line)
    print(f"clean accounts: {len(accounts)}  "
          f"{dict(Counter(a['segment'] for a in accounts))}")

    print("\n=== Today: average profit per account ===")
    seg_avg, overall, counts = by_segment(accounts, CURRENT)
    for s in ("transactor", "mixed", "revolver"):
        print(f"  {s:<10} n={counts[s]:>2}   ${seg_avg[s]:>8,.2f}")
    simple = sum(seg_avg.values()) / len(seg_avg)
    print(f"  portfolio (weighted by accounts) ${overall:,.2f}")
    print(f"  average of the 3 segment averages ${simple:,.2f}  <- wrong")

    print("\n=== Scenario comparison (avg profit per account) ===")
    print(f"  {'scenario':<14}{'transactor':>12}{'mixed':>10}{'revolver':>10}{'portfolio':>11}")
    for name, rates, lift_key, cap in SCENARIOS:
        seg_avg, overall, _ = by_segment(accounts, rates, LIFT[lift_key], cap)
        print(f"  {name:<14}{seg_avg['transactor']:>12,.2f}{seg_avg['mixed']:>10,.2f}"
              f"{seg_avg['revolver']:>10,.2f}{overall:>11,.2f}")

    print("\n=== Break-even checks ===")
    for name, rates in (("Current", CURRENT), ("A", OPTION_A)):
        margin = INTERCHANGE - rates["other"]
        print(f"  {name}: margin per $1 of spend = {margin:+.3%}")
    shares = sorted(dg_share(a) for a in accounts)
    above = sum(1 for x in shares if x > 0.5)
    print("  B: margin is +1% on 'other' and -1% on dining+grocery -> break-even share 50%")
    print(f"     accounts with more than 50% of spend in dining+grocery: {above}/{len(shares)}")

    print("\n=== Cap bug check (one heavy grocery + dining spender) ===")
    heavy = {"dining": 5_000.0, "grocery": 4_000.0, "other": 2_000.0}
    print(f"  correct (combined cap): ${rewards_cost(heavy, OPTION_B, CAP):,.2f}")
    print(f"  buggy (per-category cap): ${rewards_cost_BUGGY(heavy, OPTION_B, CAP):,.2f}")

    print("\n=== Portfolio totals scaled to 2,000,000 accounts ===")
    book = 2_000_000
    base = by_segment(accounts, CURRENT)[1]
    print(f"  {'design':<14}{'change vs today':>18}{'extra accounts needed/yr':>28}")
    for name, rates, lift_key, cap in SCENARIOS[1:]:
        new = by_segment(accounts, rates, LIFT[lift_key], cap)[1]
        extra = breakeven_extra_accounts(base, new, book)
        change = f"${(new - base) * book / 1e6:,.1f}M/yr"
        print(f"  {name:<14}{change:>18}{f'{extra:,.0f} ({extra / book:.1%})':>28}")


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
    rows = load_rows(RAW_CSV)
    def cleaned():
        accts, _ = clean(rows)
        return len(accts) == 30 and Counter(a["segment"] for a in accts) == \
            Counter({"transactor": 13, "mixed": 10, "revolver": 7})
    def today():
        accts, _ = clean(rows)
        seg, overall, _ = by_segment(accts, CURRENT)
        return math.isclose(round(overall, 2), 307.06) and math.isclose(round(seg["transactor"], 2), 65.69)
    def b_cap():
        accts, _ = clean(rows)
        return math.isclose(round(by_segment(accts, OPTION_B, LIFT["B"], CAP)[1], 2), 290.80)
    heavy = {"dining": 5_000.0, "grocery": 4_000.0, "other": 2_000.0}
    _run_checks("Case 3", [
        ("profile finds every issue", lambda: profile(rows)["duplicate ids"] == 1
         and profile(rows)["apr given as percent"] == 1 and profile(rows)["messy segment label"] == 2),
        ("cleaning keeps 30 accounts", cleaned),
        ("today: $307.06 per account", today),
        ("combined cap = $230 cash back", lambda: math.isclose(rewards_cost(heavy, OPTION_B, CAP), 230)),
        ("B + cap: $290.80 per account", b_cap),
        ("break-even extra accounts", lambda: round(breakeven_extra_accounts(307.06, 290.80, 2_000_000)) == 111_829),
    ])


if __name__ == "__main__":
    import sys
    self_check() if "--check" in sys.argv else main()

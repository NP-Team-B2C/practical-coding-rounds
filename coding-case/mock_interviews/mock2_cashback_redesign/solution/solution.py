"""Reference answers for Mock 2. Run from the mock's folder: python solution/solution.py"""
import csv
import os

CURRENT_RATE = 0.015
PROPOSED = {"dining": 0.03, "grocery": 0.02, "other": 0.01}
FLAT_INTERCHANGE = 0.020
# Stage 4 reveals (interviewer gives these only when asked or when the candidate gets there)
MISSING_ACCOUNTS = {"Small business owners": 150_000}       # recruiter data fix
RETIREE_GAP_IS_TRAVEL_EARNING_OTHER = True                   # the missing 5% is travel, earns "other"
CATEGORY_INTERCHANGE = {"dining": 0.022, "grocery": 0.016, "other": 0.020}
SPEND_LIFT = {"Students": 0.10, "Young professionals": 0.12, "Families": 0.06, "Retirees": 0.0,
              "Small business owners": -0.03}

HERE = os.path.dirname(__file__)


def pct(x: str) -> float:
    x = x.strip()
    return float(x[:-1]) / 100 if x.endswith("%") else float(x)


def load_clean(path):
    issues, seen, rows = [], set(), []
    for i, r in enumerate(csv.DictReader(open(path)), start=2):
        seg = r["segment"].strip()
        if seg in seen:
            issues.append(f"line {i}: duplicate segment {seg!r} dropped")
            continue
        seen.add(seg)
        acc = r["accounts"].replace(",", "").strip()
        if not acc:
            issues.append(f"line {i}: accounts missing for {seg!r} (asked interviewer: {MISSING_ACCOUNTS.get(seg)})")
            acc = MISSING_ACCOUNTS[seg]
        shares = {k: pct(r[f"{k}_share"]) for k in PROPOSED}
        total = sum(shares.values())
        if abs(total - 1) > 1e-9:
            issues.append(f"line {i}: shares for {seg!r} sum to {total:.2f}; gap treated as 'other' after asking")
            shares["other"] += 1 - total
        rows.append({"segment": seg, "accounts": int(acc), "monthly_spend": float(r["monthly_spend"]), "shares": shares})
    return rows, issues


def weighted(rates, shares):
    return sum(rates[k] * shares[k] for k in rates)


def run():
    rows, issues = load_clean(os.path.join(HERE, "..", "data", "segments.csv"))
    print("Data issues found:")
    for s in issues:
        print("  -", s)
    print("\nStage 2/3 (flat 2.0% interchange):")
    tot = {"spend": 0, "old": 0, "new": 0, "old_rw": 0, "new_rw": 0}
    for r in rows:
        spend = r["accounts"] * r["monthly_spend"] * 12
        rate = weighted(PROPOSED, r["shares"])
        old_p, new_p = spend * (FLAT_INTERCHANGE - CURRENT_RATE), spend * (FLAT_INTERCHANGE - rate)
        lift_needed = (FLAT_INTERCHANGE - CURRENT_RATE) / (FLAT_INTERCHANGE - rate) - 1
        r.update(spend=spend, rate=rate)
        print(f"  {r['segment']:22s} spend=${spend/1e9:6.2f}B new rate={rate*100:5.2f}% "
              f"rewards change=${spend*(rate-CURRENT_RATE)/1e6:8.1f}M profit old=${old_p/1e6:7.1f}M new=${new_p/1e6:7.1f}M "
              f"break-even spend lift={lift_needed*100:7.1f}%")
        tot["spend"] += spend; tot["old"] += old_p; tot["new"] += new_p
        tot["old_rw"] += spend * CURRENT_RATE; tot["new_rw"] += spend * rate
    print(f"  ALL spend=${tot['spend']/1e9:.2f}B portfolio reward rate {tot['new_rw']/tot['spend']*100:.3f}% vs 1.500%; "
          f"profit old=${tot['old']/1e6:.1f}M new=${tot['new']/1e6:.1f}M change=${(tot['new']-tot['old'])/1e6:.1f}M")

    print("\nStage 4 (category interchange + expected spend lift):")
    t_old = t_new = 0
    for r in rows:
        ic = weighted(CATEGORY_INTERCHANGE, r["shares"])
        old_p = r["spend"] * (ic - CURRENT_RATE)
        new_spend = r["spend"] * (1 + SPEND_LIFT[r["segment"]])
        new_p = new_spend * (ic - r["rate"])
        t_old += old_p; t_new += new_p
        be = (ic - CURRENT_RATE) / (ic - r["rate"]) - 1 if ic > r["rate"] else float("inf")
        print(f"  {r['segment']:22s} interchange={ic*100:5.3f}% margin old={(ic-CURRENT_RATE)*100:5.3f}% "
              f"new={(ic-r['rate'])*100:6.3f}% profit old=${old_p/1e6:7.1f}M new=${new_p/1e6:7.1f}M "
              f"delta=${(new_p-old_p)/1e6:7.1f}M break-even lift={be*100:7.1f}%")
    print(f"  ALL profit old=${t_old/1e6:.1f}M new=${t_new/1e6:.1f}M delta=${(t_new-t_old)/1e6:.1f}M")


if __name__ == "__main__":
    run()

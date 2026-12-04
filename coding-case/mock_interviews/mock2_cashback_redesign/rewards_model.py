"""Rewards redesign model, version 1 (written in a hurry by an analyst who has since left).

Current card: 1.5% cash back on everything.
Proposed card: 3% dining, 2% grocery, 1% everything else.
Interchange (the bank's revenue on purchases) is 2.0% of spend.
"""
import csv

CURRENT_RATE = 1.5
PROPOSED = {"dining": 3.0, "grocery": 2.0, "other": 1.0}
INTERCHANGE = 2.0


def load(path):
    rows = []
    for r in csv.DictReader(open(path)):
        rows.append({
            "segment": r["segment"],
            "accounts": int(r["accounts"] or 0),
            "monthly_spend": float(r["monthly_spend"]),
            "shares": {k: float(r[f"{k}_share"].strip("%")) for k in PROPOSED},
        })
    return rows


def proposed_rate(shares):
    # average reward rate for the segment, in percent
    return sum(PROPOSED[k] for k in shares) / len(shares)


def annual_spend(row):
    return row["accounts"] * row["monthly_spend"]


def summary(path):
    out = []
    for row in load(path):
        spend = annual_spend(row)
        new_rate = proposed_rate(row["shares"])
        out.append((row["segment"], spend, new_rate,
                     spend * (INTERCHANGE - CURRENT_RATE) / 100,
                     spend * (INTERCHANGE - new_rate) / 100))
    return out


if __name__ == "__main__":
    for seg, spend, rate, old_profit, new_profit in summary("data/segments.csv"):
        print(f"{seg:24s} spend={spend:,.0f} rate={rate:.2f}% old={old_profit:,.0f} new={new_profit:,.0f}")

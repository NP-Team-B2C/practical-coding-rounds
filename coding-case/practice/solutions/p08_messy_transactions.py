"""
P8 - Data quality: merchant metrics from a messy transaction export
Compute, per merchant: gross sales, refunds, net sales, orders, average order
value (gross / orders) and refund rate (refunds / gross), all in USD.
"""
import csv
import io
import math
from collections import Counter, defaultdict

FX_TO_USD = {"USD": 1.00, "EUR": 1.08}

RAW = """txn_id,timestamp,merchant,amount,currency,status,customer_id
T001,2026-11-01T09:12:00,Coffee Hub,4.50,USD,settled,C01
T002,2026-11-01T09:45:00,coffee hub ,5.25,USD,settled,C02
T003,2026-11-01T10:02:00,COFFEE HUB,$12.00,USD,settled,C03
T004,2026-11-01T11:30:00,Book Nook,25.00,USD,settled,C01
T004,2026-11-01T11:30:00,Book Nook,25.00,USD,settled,C01
T006,2026-11-02T14:00:00,Book Nook,-25.00,USD,settled,C01
T007,2026-11-02T15:10:00,Tech Town,"1,250.00",USD,settled,C04
T008,2026-11-02T15:20:00,Tech Town,899.00,USD,declined,C05
T009,2026-11-03T08:00:00,TEST_MERCHANT,1.00,USD,settled,C99
T010,2026-11-03T12:00:00,Tech Town,200.00,EUR,settled,C06
T011,2026-11-03T12:30:00,Book Nook,,USD,settled,C07
T012,2026-11-04T09:00:00,Coffee Hub,6.75,USD,reversed,C02
T013,2026-11-04T16:45:00,Tech Town,-150.00,USD,settled,C04
T014,2026-11-05T10:15:00,Book Nook,40.00,EUR,settled,C08
T015,2026-11-05T13:00:00,Coffee Hub,3.95,USD,settled,C09
"""


def parse_amount(text):
    """Task 1: '$1,250.00' -> 1250.0 ; '' -> None"""
    text = (text or "").strip().replace("$", "").replace(",", "")
    return float(text) if text else None


def normalize_merchant(name):
    """Task 2: ' coffee  HUB ' -> 'Coffee Hub'"""
    return " ".join(name.split()).title()


def clean(raw):
    """Task 3: return (rows, quality) where rows are usable settled
    transactions with 'merchant' normalized and 'usd' amount, and quality
    is a Counter of every issue found."""
    rows, quality, seen = [], Counter(), set()
    for r in csv.DictReader(io.StringIO(raw)):
        if r["txn_id"] in seen:
            quality["duplicate txn_id"] += 1
            continue
        seen.add(r["txn_id"])
        if r["merchant"].strip().upper().startswith("TEST"):
            quality["test merchant"] += 1
            continue
        if r["status"] != "settled":
            quality[f"status {r['status']}"] += 1
            continue
        amount = parse_amount(r["amount"])
        if amount is None:
            quality["missing amount"] += 1
            continue
        if r["currency"] != "USD":
            quality["converted currency"] += 1
        merchant = normalize_merchant(r["merchant"])
        if merchant != r["merchant"]:
            quality["merchant name fixed"] += 1
        rows.append({**r, "merchant": merchant,
                     "usd": round(amount * FX_TO_USD[r["currency"]], 2)})
    return rows, quality


def merchant_metrics(rows):
    """Task 4: dict merchant -> metrics dict."""
    m = defaultdict(lambda: {"gross": 0.0, "refunds": 0.0, "orders": 0})
    for r in rows:
        stats = m[r["merchant"]]
        if r["usd"] >= 0:
            stats["gross"] += r["usd"]
            stats["orders"] += 1
        else:
            stats["refunds"] += -r["usd"]
    out = {}
    for name, s in m.items():
        out[name] = {**s, "net": s["gross"] - s["refunds"],
                     "aov": s["gross"] / s["orders"] if s["orders"] else 0.0,
                     "refund_rate": s["refunds"] / s["gross"] if s["gross"] else 0.0}
    return out


def run_tests():
    assert parse_amount("$1,250.00") == 1250.0 and parse_amount("") is None
    assert normalize_merchant(" coffee  HUB ") == "Coffee Hub"
    rows, quality = clean(RAW)
    assert len(rows) == 10
    assert quality["duplicate txn_id"] == 1 and quality["test merchant"] == 1
    assert quality["missing amount"] == 1 and quality["converted currency"] == 2
    m = merchant_metrics(rows)
    assert set(m) == {"Coffee Hub", "Book Nook", "Tech Town"}
    assert math.isclose(m["Coffee Hub"]["gross"], 25.70)
    assert math.isclose(m["Book Nook"]["net"], 43.20)
    assert math.isclose(m["Tech Town"]["aov"], 733.00)
    assert math.isclose(round(m["Book Nook"]["refund_rate"], 3), 0.367)
    print("P8: all tests passed")
    print("  data quality:")
    for issue, n in quality.items():
        print(f"    {issue:<22}{n}")
    print(f"  {'merchant':<12}{'gross':>10}{'refunds':>9}{'net':>10}{'orders':>8}{'AOV':>9}{'refund %':>10}")
    for name, s in sorted(m.items()):
        print(f"  {name:<12}{s['gross']:>10,.2f}{s['refunds']:>9,.2f}{s['net']:>10,.2f}"
              f"{s['orders']:>8}{s['aov']:>9,.2f}{s['refund_rate']:>10.1%}")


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

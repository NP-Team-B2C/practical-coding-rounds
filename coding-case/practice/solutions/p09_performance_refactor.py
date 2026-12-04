"""
P9 - Performance: make the fraud-ops report fast enough for a full day of data
The report has two parts. Both work on small samples but time out on a day
of transactions. Keep the output identical; change the algorithm.
"""
import heapq
import random
import time
from collections import defaultdict


def make_transactions(n, seed=5, dup_rate=0.003):
    rng = random.Random(seed)
    cards = [f"card{i:04d}" for i in range(800)]
    merchants = [f"m{i:03d}" for i in range(250)]
    amounts = [4.99, 9.99, 12.50, 19.99, 25.00, 49.99, 75.00, 120.00]
    txns = []
    for i in range(n):
        t = {"id": i, "card": rng.choice(cards), "merchant": rng.choice(merchants),
             "amount": rng.choice(amounts), "ts": rng.randint(0, 86_399)}
        txns.append(t)
        if rng.random() < dup_rate:                       # inject a repeat charge
            txns.append({**t, "id": n + i, "ts": t["ts"] + rng.randint(1, 50)})
    return txns


def possible_duplicates_naive(txns, window=60):
    """Ids of charges that repeat an earlier charge (same card, merchant and
    amount) within `window` seconds. O(n^2)."""
    flagged = set()
    for a in txns:
        for b in txns:
            if (a["id"] != b["id"] and a["card"] == b["card"]
                    and a["merchant"] == b["merchant"] and a["amount"] == b["amount"]
                    and 0 <= b["ts"] - a["ts"] <= window and (b["ts"], b["id"]) > (a["ts"], a["id"])):
                flagged.add(b["id"])
    return flagged


def top_merchants_naive(txns, k=3):
    totals = []
    for m in {t["merchant"] for t in txns}:                         # O(m)
        totals.append((sum(t["amount"] for t in txns if t["merchant"] == m), m))  # O(n)
    totals.sort(reverse=True)
    return [m for _, m in totals[:k]]


def possible_duplicates(txns, window=60):
    """Task 1: same output as the naive version in O(n log n)."""
    groups = defaultdict(list)                       # one pass: bucket by key
    for t in txns:
        groups[(t["card"], t["merchant"], t["amount"])].append(t)
    flagged = set()
    for items in groups.values():                    # small groups, sort each
        items.sort(key=lambda t: (t["ts"], t["id"]))
        for prev, cur in zip(items, items[1:]):
            if cur["ts"] - prev["ts"] <= window:     # sorted: only neighbours matter
                flagged.add(cur["id"])
    return flagged


def top_merchants(txns, k=3):
    """Task 2: same output as the naive version in O(n + m log k)."""
    totals = defaultdict(float)
    for t in txns:
        totals[t["merchant"]] += t["amount"]
    return [m for _, m in heapq.nlargest(k, ((v, m) for m, v in totals.items()))]


def run_tests():
    small = make_transactions(2_000)
    assert possible_duplicates(small) == possible_duplicates_naive(small)
    assert top_merchants(small) == top_merchants_naive(small)
    print("P9: all tests passed (fast versions match the naive ones)")
    for n in (2_000, 4_000):
        data = make_transactions(n)
        t0 = time.perf_counter(); possible_duplicates_naive(data); t1 = time.perf_counter()
        possible_duplicates(data); t2 = time.perf_counter()
        print(f"  duplicates, n={n:,}: naive {t1 - t0:.2f}s  fast {t2 - t1:.4f}s")
    day = make_transactions(500_000)
    t0 = time.perf_counter(); d = possible_duplicates(day); top = top_merchants(day)
    print(f"  full day n={len(day):,}: {len(d):,} flagged, top {top} "
          f"in {time.perf_counter() - t0:.2f}s")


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

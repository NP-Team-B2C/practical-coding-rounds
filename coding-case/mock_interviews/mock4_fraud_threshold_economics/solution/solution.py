"""Reference answers for Mock 4. Run from the mock's folder: python solution/solution.py"""
import csv
import os

RECOVERY_RATE = 0.20
FP_FIXED_COST = 4.75
FP_INTERCHANGE = 0.02
ALERT_COST = 4.00
ANNUAL_TXNS = 50_000_000             # the 20,000-row sample stands for one year of this product line
REVIEW_CAPACITY = 0.010              # Stage 4 reveal: ops can work at most 1.0% of transactions
SERVING_COST_PER_1K = {"a": 0.05, "b": 2.00}   # Stage 5 reveal: $ per 1,000 inferences (B needs GPUs)

HERE = os.path.dirname(__file__)


def load(model):
    rows = list(csv.DictReader(open(os.path.join(HERE, "..", "data", "scored_txns.csv"))))
    return [(float(r[f"score_model_{model}"]), int(r["is_fraud"]), float(r["amount"])) for r in rows]


def evaluate(rows, t):
    tp = fp = fn = tn = 0
    loss = fp_cost = 0.0
    for score, fraud, amount in rows:
        flagged = score >= t                                  # policy says "at or above"
        if flagged and fraud:
            tp += 1
        elif flagged:
            fp += 1
            fp_cost += FP_FIXED_COST + FP_INTERCHANGE * amount
        elif fraud:
            fn += 1
            loss += amount * (1 - RECOVERY_RATE)              # dollars, net of recovery
        else:
            tn += 1
    n = len(rows)
    cost = loss + fp_cost + tp * ALERT_COST
    return {"t": t, "tp": tp, "fp": fp, "fn": fn, "accuracy": (tp + tn) / n,
            "precision": tp / max(tp + fp, 1), "recall": tp / max(tp + fn, 1),
            "flagged_rate": (tp + fp) / n, "cost": cost, "cost_per_1k": cost / n * 1000}


def sweep(rows):
    return [evaluate(rows, i / 100) for i in range(1, 100)]


def show(label, r, scale):
    print(f"  {label:34s} t={r['t']:.2f} cost/1k txns=${r['cost_per_1k']:7.2f} annual=${r['cost'] * scale / 1e6:7.1f}M "
          f"recall={r['recall']:.1%} precision={r['precision']:.1%} flagged={r['flagged_rate']:.2%} acc={r['accuracy']:.2%}")


if __name__ == "__main__":
    out = {}
    for model in ("a", "b"):
        rows = load(model)
        scale = ANNUAL_TXNS / len(rows)
        res = sweep(rows)
        no_model = evaluate(rows, 1.01)
        by_acc = max(res, key=lambda r: r["accuracy"])
        by_cost = min(res, key=lambda r: r["cost"])
        feasible = [r for r in res if r["flagged_rate"] <= REVIEW_CAPACITY]
        by_cost_cap = min(feasible, key=lambda r: r["cost"])
        serve = SERVING_COST_PER_1K[model] * ANNUAL_TXNS / 1000
        print(f"Model {model.upper()} (serving cost ${serve / 1e3:,.1f}K a year)")
        show("block nothing", no_model, scale)
        show("t = 0.50", evaluate(rows, 0.50), scale)
        show("max accuracy (the draft)", by_acc, scale)
        show("min cost (Stage 3)", by_cost, scale)
        show("min cost within 1% capacity", by_cost_cap, scale)
        out[model] = (by_cost_cap["cost"] * scale + serve, by_cost["cost"] * scale + serve)
    print(f"\nTotal annual cost incl. serving, within capacity: A=${out['a'][0] / 1e6:.1f}M B=${out['b'][0] / 1e6:.1f}M "
          f"-> B saves ${(out['a'][0] - out['b'][0]) / 1e6:.1f}M a year")

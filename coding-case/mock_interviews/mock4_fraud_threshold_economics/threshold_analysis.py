"""Threshold choice for the card fraud model (first draft from the modelling team).

Policy: block the transaction when the model score is at or above the threshold.
Business inputs are in brief.md.
"""
import csv

RECOVERY_RATE = 0.20        # share of fraud losses recovered (chargebacks, merchant liability)
FP_FIXED_COST = 4.75        # $ per wrongly blocked good transaction (servicing + expected attrition)
FP_INTERCHANGE = 0.02       # lost interchange on a blocked good transaction, share of amount
ALERT_COST = 4.00           # $ to handle a correctly blocked fraud (notify, reissue workflow)


def load(path, model="a"):
    rows = list(csv.DictReader(open(path)))
    return [(float(r[f"score_model_{model}"]), int(r["is_fraud"]), float(r["amount"])) for r in rows]


def evaluate(rows, t):
    tp = fp = fn = tn = 0
    for score, fraud, amount in rows:
        flagged = score > t
        if flagged and fraud: tp += 1
        elif flagged: fp += 1
        elif fraud: fn += 1
        else: tn += 1
    accuracy = (tp + tn) / len(rows)
    fraud_loss = fn * 100 * RECOVERY_RATE
    fp_cost = fp * FP_FIXED_COST
    flagged_rate = (tp + fp) / max(tp + fn, 1)
    return {"t": t, "accuracy": accuracy, "cost": fraud_loss + fp_cost + tp * ALERT_COST, "flagged_rate": flagged_rate}


def best_threshold(rows):
    results = [evaluate(rows, i / 100) for i in range(1, 100)]
    return max(results, key=lambda r: r["accuracy"])


if __name__ == "__main__":
    rows = load("data/scored_txns.csv")
    print(best_threshold(rows))

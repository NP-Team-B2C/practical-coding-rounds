"""Generates scored_txns.csv (synthetic; seed fixed so numbers in the guide match)."""
import csv
import os

import numpy as np

rng = np.random.default_rng(20261202)
N = 20000
is_fraud = rng.random(N) < 0.011
score_a = np.where(is_fraud, rng.beta(4.0, 2.2, N), rng.beta(1.2, 9.0, N))
score_b = np.where(is_fraud, rng.beta(5.5, 2.0, N), rng.beta(1.2, 12.0, N))
amount = np.where(is_fraud, rng.lognormal(5.0, 0.9, N), rng.lognormal(3.9, 0.9, N))
with open(os.path.join(os.path.dirname(__file__), "scored_txns.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["txn_id", "amount", "is_fraud", "score_model_a", "score_model_b"])
    for i in range(N):
        w.writerow([f"t{i:05d}", f"{amount[i]:.2f}", int(is_fraud[i]), f"{score_a[i]:.4f}", f"{score_b[i]:.4f}"])

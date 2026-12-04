"""Production monitoring helpers. See FEAT-204 in TASKS.md."""
from __future__ import annotations

import math
from typing import List, Sequence


def bin_shares(values: Sequence[float], edges: Sequence[float]) -> List[float]:
    """Share of values falling in each [edges[i], edges[i+1]) bin."""
    counts = [0] * (len(edges) - 1)
    for v in values:
        for i in range(len(edges) - 1):
            if edges[i] <= v < edges[i + 1]:
                counts[i] += 1
                break
    total = sum(counts) or 1
    return [c / total for c in counts]


def population_stability_index(expected: Sequence[float], actual: Sequence[float], eps: float = 1e-4) -> float:
    """FEAT-204: PSI = sum((a - e) * ln(a / e)) over bins, with shares floored at eps so empty bins
    do not produce log(0). Rule of thumb: < 0.1 stable, 0.1 to 0.2 watch, > 0.2 investigate."""
    if len(expected) != len(actual):
        raise ValueError("expected and actual must have the same number of bins")
    psi = 0.0
    for e, a in zip(expected, actual):
        e, a = max(e, eps), max(a, eps)
        psi += (a - e) * math.log(a / e)
    return psi


def amount_drift_report(amounts: Sequence[float], drift_cfg: dict) -> dict:
    live = bin_shares(amounts, drift_cfg["amount_edges"])
    psi = population_stability_index(drift_cfg["baseline_shares"], live)
    return {"psi": round(psi, 4), "alert": psi > drift_cfg["psi_alert"], "live_shares": [round(x, 4) for x in live],
            "n": len(amounts)}

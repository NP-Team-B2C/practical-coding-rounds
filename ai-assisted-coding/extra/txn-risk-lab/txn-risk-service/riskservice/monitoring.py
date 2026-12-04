"""Production monitoring helpers. See FEAT-204 in TASKS.md."""
from __future__ import annotations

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
    """PSI between two binned distributions given as shares. Not implemented yet (FEAT-204)."""
    raise NotImplementedError("FEAT-204")

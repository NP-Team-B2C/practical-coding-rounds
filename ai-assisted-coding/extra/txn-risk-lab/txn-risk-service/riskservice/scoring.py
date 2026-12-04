"""Logistic scoring model and decision policy."""
from __future__ import annotations

import math
from typing import Dict, List, Tuple


def sigmoid(z: float) -> float:
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    ez = math.exp(z)
    return ez / (1.0 + ez)


def contributions(features: Dict[str, float], weights: Dict[str, float]) -> Dict[str, float]:
    return {k: weights.get(k, 0.0) * v for k, v in features.items()}


def score(features: Dict[str, float], model: Dict) -> float:
    z = model["intercept"] + sum(contributions(features, model["weights"]).values())
    return sigmoid(z)


def decide(p: float, rule_hits: List[str], thresholds: Dict[str, float]) -> str:
    if rule_hits:
        return "decline"
    if p >= thresholds["decline"]:
        return "decline"
    if p >= thresholds["review"]:
        return "review"
    return "approve"


def top_reasons(features: Dict[str, float], weights: Dict[str, float], k: int = 3) -> List[Tuple[str, float]]:
    """Placeholder: returns every feature name. See FEAT-202 in TASKS.md."""
    return [(name, 0.0) for name in features]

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


def thresholds_for(category: str, cfg: Dict) -> Dict[str, float]:
    """FEAT-201: per-category overrides on top of the global thresholds, without mutating config."""
    merged = dict(cfg["thresholds"])
    merged.update(cfg.get("category_thresholds", {}).get(category, {}))
    if not 0.0 <= merged["review"] <= merged["decline"] <= 1.0:
        raise ValueError(f"bad thresholds for {category!r}: {merged}")
    return merged


def decide(p: float, rule_hits: List[str], thresholds: Dict[str, float]) -> str:
    if rule_hits:
        return "decline"
    if p >= thresholds["decline"]:
        return "decline"
    if p >= thresholds["review"]:
        return "review"
    return "approve"


REASON_CODES = {
    "amount_z": "AMOUNT_UNUSUAL_FOR_ACCOUNT",
    "is_new_account": "NEW_ACCOUNT",
    "txn_count_10m": "HIGH_RECENT_ACTIVITY",
    "card_not_present": "CARD_NOT_PRESENT",
    "night_time": "UNUSUAL_HOUR",
    "merchant_risk": "HIGH_RISK_MERCHANT_CATEGORY",
    "foreign": "FOREIGN_MERCHANT",
    "country_changed": "COUNTRY_CHANGED",
}


def top_reasons(features: Dict[str, float], weights: Dict[str, float], k: int = 3) -> List[Tuple[str, float]]:
    """FEAT-202: up to k reason codes with the largest positive contribution to the score.

    Only features that pushed the score up are eligible; ties are broken by feature name so the
    output is deterministic (needed for audit and for stable tests).
    """
    contrib = contributions(features, weights)
    positive = [(name, c) for name, c in contrib.items() if c > 0]
    positive.sort(key=lambda x: (-x[1], x[0]))
    return [(REASON_CODES.get(name, name.upper()), round(c, 4)) for name, c in positive[:k]]

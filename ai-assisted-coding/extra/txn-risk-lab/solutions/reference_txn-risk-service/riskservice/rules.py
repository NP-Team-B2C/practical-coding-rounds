"""Hard rules. A rule hit always means decline, whatever the model score."""
from __future__ import annotations

from typing import Dict, List

from .models import Transaction


def evaluate_rules(txn: Transaction, feats: Dict[str, float], rules_cfg: Dict) -> List[str]:
    hits: List[str] = []
    if txn.merchant_category in rules_cfg.get("blocked_categories", []):
        hits.append("BLOCKED_CATEGORY")
    # VELOCITY: decline when THIS transaction is the Nth (velocity_max) or later
    # in the velocity window. txn_count_10m counts PRIOR transactions only.
    if feats["txn_count_10m"] + 1 >= rules_cfg["velocity_max"]:  # BUG-103 fix: count the current txn
        hits.append("VELOCITY")
    if feats["country_changed"] and feats["txn_count_10m"] >= 1:
        hits.append("GEO_JUMP")
    return hits

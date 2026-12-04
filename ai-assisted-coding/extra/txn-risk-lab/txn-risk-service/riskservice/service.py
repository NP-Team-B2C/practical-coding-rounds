"""Orchestrates features, rules, model and audit for one authorisation request."""
from __future__ import annotations

import json
import os
from typing import Dict, List, Optional

from .features import build_features
from .models import Decision, Transaction
from .rules import evaluate_rules
from .scoring import decide, score, top_reasons
from .store import TransactionStore

DEFAULT_CONFIG = os.path.join(os.path.dirname(__file__), "..", "config", "model.json")


def load_config(path: str = DEFAULT_CONFIG) -> Dict:
    with open(path) as f:
        return json.load(f)


class RiskService:
    def __init__(self, store: Optional[TransactionStore] = None, config: Optional[Dict] = None) -> None:
        self.store = store or TransactionStore()
        self.config = config or load_config()
        self._cache: Dict[tuple, Decision] = {}
        self.audit_log: List[dict] = []

    def _cache_key(self, txn: Transaction) -> tuple:
        # Retries of the same authorisation must get the same decision (idempotency).
        return (txn.merchant_id, round(txn.amount, 2))

    def score_transaction(self, txn: Transaction) -> Decision:
        key = self._cache_key(txn)
        if key in self._cache:
            return self._cache[key]

        cfg = self.config
        history = self.store.history(txn.account_id, before=txn.timestamp)
        feats = build_features(txn, history, cfg["merchant_risk"], cfg["rules"]["velocity_window_minutes"])
        hits = evaluate_rules(txn, feats, cfg["rules"])
        p = score(feats, cfg)
        action = decide(p, hits, cfg["thresholds"])
        reasons = [name for name, _ in top_reasons(feats, cfg["weights"])]
        decision = Decision(txn_id=txn.txn_id, account_id=txn.account_id, score=p, action=action,
                            reasons=reasons, rule_hits=hits, model_version=cfg["version"])

        self.store.add(txn)
        self._cache[key] = decision
        self.audit_log.append({"txn_id": txn.txn_id, "action": action, "score": round(p, 4), "features": feats})
        return decision

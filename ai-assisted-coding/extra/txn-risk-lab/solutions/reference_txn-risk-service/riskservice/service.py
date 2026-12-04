"""Orchestrates features, rules, model and audit for one authorisation request."""
from __future__ import annotations

import json
import os
from typing import Dict, List, Optional

from datetime import timedelta

from .features import assemble
from .models import Decision, Transaction
from .rules import evaluate_rules
from collections import OrderedDict

from .scoring import decide, score, thresholds_for, top_reasons
from .store import TransactionStore

DEFAULT_CONFIG = os.path.join(os.path.dirname(__file__), "..", "config", "model.json")


def load_config(path: str = DEFAULT_CONFIG) -> Dict:
    with open(path) as f:
        return json.load(f)


class RiskService:
    def __init__(self, store: Optional[TransactionStore] = None, config: Optional[Dict] = None) -> None:
        self.store = store or TransactionStore()
        self.config = config or load_config()
        self._cache: "OrderedDict[tuple, Decision]" = OrderedDict()
        self.cache_size = 10000  # bounded so a long-running process cannot grow without limit
        self.audit_log: List[dict] = []

    def _cache_key(self, txn: Transaction) -> tuple:
        # Retries of the same authorisation must get the same decision (idempotency).
        # BUG-102 fix: the idempotency key is the authorisation itself, scoped to the account.
        return (txn.account_id, txn.txn_id)

    def score_transaction(self, txn: Transaction) -> Decision:
        key = self._cache_key(txn)
        if key in self._cache:
            self._cache.move_to_end(key)
            return self._cache[key]

        cfg = self.config
        acct, ts = txn.account_id, txn.timestamp
        n, mean, std = self.store.amount_stats(acct, before=ts)
        window = timedelta(minutes=cfg["rules"]["velocity_window_minutes"])
        recent = self.store.recent(acct, since=ts - window, before=ts)
        feats = assemble(txn, n, mean, std, recent, self.store.last_before(acct, ts), cfg["merchant_risk"])
        hits = evaluate_rules(txn, feats, cfg["rules"])
        p = score(feats, cfg)
        action = decide(p, hits, thresholds_for(txn.merchant_category, cfg))
        reasons = [name for name, _ in top_reasons(feats, cfg["weights"])]
        decision = Decision(txn_id=txn.txn_id, account_id=txn.account_id, score=p, action=action,
                            reasons=reasons, rule_hits=hits, model_version=cfg["version"])

        self.store.add(txn)
        self._cache[key] = decision
        if len(self._cache) > self.cache_size:
            self._cache.popitem(last=False)
        self.audit_log.append({"txn_id": txn.txn_id, "action": action, "score": round(p, 4), "features": feats})
        return decision

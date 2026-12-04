"""Domain objects shared by every module in the service."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import List


@dataclass(frozen=True)
class Transaction:
    txn_id: str
    account_id: str
    amount: float
    merchant_id: str
    merchant_category: str
    timestamp: datetime
    channel: str = "card_present"  # "card_present" or "card_not_present"
    country: str = "US"


@dataclass
class Decision:
    txn_id: str
    account_id: str
    score: float
    action: str  # "approve", "review" or "decline"
    reasons: List[str] = field(default_factory=list)
    rule_hits: List[str] = field(default_factory=list)
    model_version: str = ""

    def to_dict(self) -> dict:
        return {
            "txn_id": self.txn_id,
            "account_id": self.account_id,
            "score": round(self.score, 4),
            "action": self.action,
            "reasons": list(self.reasons),
            "rule_hits": list(self.rule_hits),
            "model_version": self.model_version,
        }

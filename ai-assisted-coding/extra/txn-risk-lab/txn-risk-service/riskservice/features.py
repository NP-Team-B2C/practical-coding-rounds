"""Feature engineering for the fraud model.

Every feature here must be computable at authorisation time from the current transaction
and the account's PRIOR history only (no look-ahead). Training uses the same functions
on point-in-time history, so any change here changes training-serving parity.
"""
from __future__ import annotations

import statistics
from datetime import timedelta
from typing import Dict, List

from .models import Transaction

MAX_Z = 6.0
MIN_HISTORY = 5  # fewer prior transactions than this = cold-start account
STD_FLOOR = 1.0  # dollars; stops tiny spreads from exploding the z-score


def amount_zscore(amount: float, history_amounts: List[float]) -> float:
    """How unusual is this amount for the account, capped at MAX_Z.

    Cold-start accounts (fewer than MIN_HISTORY prior transactions) must get a neutral
    value of 0.0; the separate `is_new_account` feature carries the cold-start signal.
    """
    if not history_amounts:
        return MAX_Z
    mean = statistics.fmean(history_amounts)
    std = max(statistics.pstdev(history_amounts), STD_FLOOR)
    z = (amount - mean) / std
    return max(min(z, MAX_Z), -MAX_Z)


def txn_count_in_window(history: List[Transaction], now, window_minutes: int) -> int:
    """Number of PRIOR transactions in [now - window, now)."""
    start = now - timedelta(minutes=window_minutes)
    return sum(1 for t in history if start <= t.timestamp < now)


def is_night(txn: Transaction) -> int:
    return 1 if txn.timestamp.hour < 6 else 0


def build_features(txn: Transaction, history: List[Transaction], merchant_risk: Dict[str, float],
                   window_minutes: int = 10) -> Dict[str, float]:
    amounts = [t.amount for t in history]
    last_country = history[-1].country if history else txn.country
    return {
        "amount_z": amount_zscore(txn.amount, amounts),
        "is_new_account": 1.0 if len(history) < MIN_HISTORY else 0.0,
        "txn_count_10m": float(txn_count_in_window(history, txn.timestamp, window_minutes)),
        "card_not_present": 1.0 if txn.channel == "card_not_present" else 0.0,
        "night_time": float(is_night(txn)),
        "merchant_risk": merchant_risk.get(txn.merchant_category, merchant_risk.get("default", 0.2)),
        "foreign": 1.0 if txn.country != "US" else 0.0,
        "country_changed": 1.0 if txn.country != last_country else 0.0,
    }

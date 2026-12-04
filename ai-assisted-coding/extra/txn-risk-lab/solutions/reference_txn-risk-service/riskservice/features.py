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
    if len(history_amounts) < MIN_HISTORY:  # BUG-101 fix: cold start is neutral, not maximal
        return 0.0
    mean = statistics.fmean(history_amounts)
    std = max(statistics.pstdev(history_amounts), STD_FLOOR)
    z = (amount - mean) / std
    return max(min(z, MAX_Z), -MAX_Z)


def zscore_from_stats(amount: float, n: int, mean: float, std: float) -> float:
    """Same result as amount_zscore, from precomputed (n, mean, pstdev). Used on the fast path."""
    if n < MIN_HISTORY:
        return 0.0
    z = (amount - mean) / max(std, STD_FLOOR)
    return max(min(z, MAX_Z), -MAX_Z)


def txn_count_in_window(history: List[Transaction], now, window_minutes: int) -> int:
    """Number of PRIOR transactions in [now - window, now)."""
    start = now - timedelta(minutes=window_minutes)
    return sum(1 for t in history if start <= t.timestamp < now)


def is_night(txn: Transaction) -> int:
    return 1 if txn.timestamp.hour < 6 else 0


def build_features(txn: Transaction, history: List[Transaction], merchant_risk: Dict[str, float],
                   window_minutes: int = 10) -> Dict[str, float]:
    """Reference (slow) path: full history in, features out. Training uses this one."""
    n = len(history)
    amounts = [t.amount for t in history]
    mean = statistics.fmean(amounts) if amounts else 0.0
    std = statistics.pstdev(amounts) if amounts else 0.0
    recent = [t for t in history if t.timestamp >= txn.timestamp - timedelta(minutes=window_minutes)]
    return assemble(txn, n, mean, std, recent, history[-1] if history else None, merchant_risk)


def assemble(txn: Transaction, n: int, mean: float, std: float, recent: List[Transaction],
             last: "Transaction | None", merchant_risk: Dict[str, float]) -> Dict[str, float]:
    """Shared by the slow path and the store-backed fast path, so both produce identical features."""
    last_country = last.country if last else txn.country
    return {
        "amount_z": zscore_from_stats(txn.amount, n, mean, std),
        "is_new_account": 1.0 if n < MIN_HISTORY else 0.0,
        "txn_count_10m": float(sum(1 for t in recent if t.timestamp < txn.timestamp)),
        "card_not_present": 1.0 if txn.channel == "card_not_present" else 0.0,
        "night_time": float(is_night(txn)),
        "merchant_risk": merchant_risk.get(txn.merchant_category, merchant_risk.get("default", 0.2)),
        "foreign": 1.0 if txn.country != "US" else 0.0,
        "country_changed": 1.0 if txn.country != last_country else 0.0,
    }

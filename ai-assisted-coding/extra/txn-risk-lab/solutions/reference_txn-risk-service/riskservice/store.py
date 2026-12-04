"""In-memory transaction history. Production uses a feature store; the interface is the same.

PERF-301: history is kept sorted on insert, and `before` is answered with a binary search,
so a lookup no longer sorts and filters the whole account history on every request.
"""
from __future__ import annotations

from bisect import bisect_left, insort
from collections import defaultdict
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from .models import Transaction


class TransactionStore:
    def __init__(self) -> None:
        self._txns: Dict[str, List[Transaction]] = defaultdict(list)
        self._times: Dict[str, List[datetime]] = defaultdict(list)
        # prefix sums of amount and amount^2 (index i = totals over the first i txns)
        self._s: Dict[str, List[float]] = defaultdict(lambda: [0.0])
        self._q: Dict[str, List[float]] = defaultdict(lambda: [0.0])

    def add(self, txn: Transaction) -> None:
        times, txns = self._times[txn.account_id], self._txns[txn.account_id]
        acct = txn.account_id
        if not times or txn.timestamp >= times[-1]:  # common case: arrives in order, O(1)
            times.append(txn.timestamp)
            txns.append(txn)
            self._s[acct].append(self._s[acct][-1] + txn.amount)
            self._q[acct].append(self._q[acct][-1] + txn.amount ** 2)
        else:  # late event: keep lists sorted and rebuild prefix sums, O(n) but rare
            i = bisect_left(times, txn.timestamp)
            times.insert(i, txn.timestamp)
            txns.insert(i, txn)
            s, q = [0.0], [0.0]
            for t in txns:
                s.append(s[-1] + t.amount)
                q.append(q[-1] + t.amount ** 2)
            self._s[acct], self._q[acct] = s, q

    def history(self, account_id: str, before: Optional[datetime] = None) -> List[Transaction]:
        txns = self._txns.get(account_id, [])
        if before is None:
            return list(txns)
        return txns[: bisect_left(self._times.get(account_id, []), before)]

    def recent(self, account_id: str, since: datetime, before: datetime) -> List[Transaction]:
        """Transactions with since <= timestamp < before, in O(log n + k)."""
        times = self._times.get(account_id, [])
        return self._txns.get(account_id, [])[bisect_left(times, since): bisect_left(times, before)]

    def last_before(self, account_id: str, before: datetime) -> Optional[Transaction]:
        i = bisect_left(self._times.get(account_id, []), before)
        return self._txns[account_id][i - 1] if i else None

    def amount_stats(self, account_id: str, before: datetime) -> Tuple[int, float, float]:
        """(n, mean, population std) of amounts strictly before `before`, in O(log n)."""
        n = bisect_left(self._times.get(account_id, []), before)
        if n == 0:
            return 0, 0.0, 0.0
        s, q = self._s[account_id][n], self._q[account_id][n]
        mean = s / n
        var = max(q / n - mean * mean, 0.0)  # clamp tiny negative values from float cancellation
        return n, mean, var ** 0.5

    def count(self, account_id: str) -> int:
        return len(self._txns.get(account_id, []))

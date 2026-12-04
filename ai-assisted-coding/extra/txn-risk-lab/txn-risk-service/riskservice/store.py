"""In-memory transaction history. Production uses a feature store; the interface is the same."""
from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from typing import Dict, List, Optional

from .models import Transaction


class TransactionStore:
    def __init__(self) -> None:
        self._by_account: Dict[str, List[Transaction]] = defaultdict(list)

    def add(self, txn: Transaction) -> None:
        self._by_account[txn.account_id].append(txn)

    def history(self, account_id: str, before: Optional[datetime] = None) -> List[Transaction]:
        """Return the account's transactions in time order, optionally only those strictly before `before`."""
        txns = sorted(self._by_account.get(account_id, []), key=lambda t: t.timestamp)
        if before is not None:
            txns = [t for t in txns if t.timestamp < before]
        return txns

    def count(self, account_id: str) -> int:
        return len(self._by_account.get(account_id, []))

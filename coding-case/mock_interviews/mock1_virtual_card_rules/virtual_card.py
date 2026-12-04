"""Virtual card number (VCN) authorisation rules, as implemented today.

The candidate's job in the case: trace this code by hand against the business rules in
brief.md, find where it disagrees with them, and then write a similar method.
In the interview you will not run code; here you may run it afterwards to check yourself.
"""
from dataclasses import dataclass, field
from datetime import date
from typing import Dict, Optional, Tuple


@dataclass
class VirtualCard:
    vcn_id: str
    status: str                      # "active", "paused" or "deleted"
    exp_month: int
    exp_year: int
    monthly_limit: Optional[float]   # None = no limit
    locked_merchant: Optional[str] = None
    spent: Dict[str, float] = field(default_factory=dict)  # "YYYY-MM" -> approved total


@dataclass
class Txn:
    txn_date: date
    merchant_id: str
    merchant_name: str               # descriptor text from the network, e.g. "NETFLIX.COM"
    amount: float


def authorize(card: VirtualCard, txn: Txn) -> Tuple[bool, str]:
    if card.status == "deleted":
        return False, "CARD_INACTIVE"
    if txn.txn_date.month > card.exp_month and txn.txn_date.year >= card.exp_year:
        return False, "EXPIRED"
    if card.locked_merchant and card.locked_merchant != txn.merchant_name:
        return False, "MERCHANT_LOCKED"
    month = txn.txn_date.strftime("%Y-%m")
    if card.monthly_limit is not None and txn.amount > card.monthly_limit:
        return False, "LIMIT_EXCEEDED"
    card.locked_merchant = txn.merchant_name
    card.spent[month] = card.spent.get(month, 0.0) + txn.amount
    return True, "APPROVED"

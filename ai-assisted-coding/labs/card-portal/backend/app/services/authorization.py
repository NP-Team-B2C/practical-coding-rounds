"""Card authorizations: approve or decline a purchase and place a hold.

Order of checks (docs/BUSINESS_RULES.md, "Authorizations"):
  1. a retry of an auth_id we have already seen returns the original decision
  2. request validation (amount, card belongs to account)
  3. decline rules: account status, card status, available credit
"""
from dataclasses import dataclass
from typing import Optional

from sqlalchemy.orm import Session

from app import clock, config
from app.errors import ValidationFailed
from app.models import Account, Card, Transaction
from app.repositories import accounts as accounts_repo
from app.repositories import cards as cards_repo
from app.repositories import transactions as txn_repo
from app.services.balances import account_balances


@dataclass
class AuthRequest:
    account_id: int
    card_id: int
    merchant: str
    category: str
    amount_cents: int
    auth_id: str


@dataclass
class AuthResult:
    approved: bool
    reason: Optional[str]
    transaction: Transaction


def normalize_category(category: str) -> str:
    value = (category or "").strip().lower()
    return value if value in config.MERCHANT_CATEGORIES else "other"


def authorize(session: Session, req: AuthRequest) -> AuthResult:
    existing = txn_repo.find_by_auth_id(session, req.auth_id)
    if existing is not None:
        # Network retry: never place a second hold for the same authorization.
        return AuthResult(existing.status != "declined", existing.decline_reason, existing)

    if req.amount_cents <= 0:
        raise ValidationFailed("amount_cents must be positive", code="invalid_amount")
    account = accounts_repo.get_account(session, req.account_id)
    card = cards_repo.get_card(session, req.card_id)
    if card.account_id != account.id:
        raise ValidationFailed("card does not belong to this account", code="card_account_mismatch")

    reason = _decline_reason(session, account, card, req.amount_cents)
    txn = Transaction(
        account_id=account.id,
        card_id=card.id,
        kind="purchase",
        merchant=req.merchant.strip(),
        category=normalize_category(req.category),
        amount_cents=req.amount_cents,
        status="declined" if reason else "pending",
        decline_reason=reason,
        auth_id=req.auth_id,
        created_at=clock.now(),
    )
    session.add(txn)
    session.commit()
    return AuthResult(approved=reason is None, reason=reason, transaction=txn)


def _decline_reason(session: Session, account: Account, card: Card, amount_cents: int) -> Optional[str]:
    if account.status != "active":
        return "account_closed"
    if card.status == "closed":
        return "card_closed"
    if card.status == "frozen":
        return "card_frozen"
    balances = account_balances(session, account)
    if amount_cents > balances.available_credit_cents:
        return "insufficient_credit"
    return None

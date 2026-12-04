"""Request and response bodies (Pydantic). Field names are the JSON contract with the frontend:
frontend/src/api/types.ts mirrors these models, so change both together."""
from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class CustomerOut(ORMModel):
    id: int
    name: str
    email: str
    account_ids: List[int]


class AccountOut(ORMModel):
    id: int
    customer_id: int
    nickname: str
    credit_limit_cents: int
    apr_bps: int
    statement_day: int
    status: str
    opened_at: datetime


class CardOut(ORMModel):
    id: int
    account_id: int
    last4: str
    kind: str
    status: str
    created_at: datetime


class TransactionOut(ORMModel):
    id: int
    account_id: int
    card_id: Optional[int]
    kind: str
    merchant: str
    category: str
    amount_cents: int
    status: str
    decline_reason: Optional[str]
    original_txn_id: Optional[int]
    created_at: datetime
    posted_at: Optional[datetime]


class TransactionPage(BaseModel):
    items: List[TransactionOut]
    page: int
    page_size: int
    total: int
    total_pages: int


class StatementOut(ORMModel):
    id: int
    account_id: int
    period_start: date
    period_end: date
    opening_balance_cents: int
    purchases_cents: int
    credits_cents: int
    payments_cents: int
    interest_cents: int
    fees_cents: int
    closing_balance_cents: int
    minimum_due_cents: int
    due_date: date


class SummaryOut(BaseModel):
    account_id: int
    credit_limit_cents: int
    posted_balance_cents: int
    pending_holds_cents: int
    available_credit_cents: int
    rewards_points: int
    last_statement: Optional[StatementOut]


class AuthorizationIn(BaseModel):
    account_id: int
    card_id: int
    merchant: str = Field(min_length=1, max_length=120)
    category: str = "other"
    amount_cents: int
    auth_id: str = Field(min_length=1, max_length=64)


class AuthorizationOut(BaseModel):
    approved: bool
    reason: Optional[str]
    transaction: TransactionOut


class RefundIn(BaseModel):
    amount_cents: int


class StatementIn(BaseModel):
    closing_date: Optional[date] = None


class PaymentIn(BaseModel):
    amount_cents: int
    scheduled_for: Optional[date] = None


class PaymentOut(ORMModel):
    id: int
    account_id: int
    amount_cents: int
    status: str
    source: str
    scheduled_for: date
    created_at: datetime
    completed_at: Optional[datetime]


class DisputeIn(BaseModel):
    transaction_id: int
    reason: str


class DisputeOut(ORMModel):
    id: int
    transaction_id: int
    reason: str
    status: str
    created_at: datetime


class RewardsOut(BaseModel):
    account_id: int
    points: int

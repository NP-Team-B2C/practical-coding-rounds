"""SQLAlchemy ORM models.

Money is always stored as integer cents. Purchases are positive amounts; refunds and other
credits are negative. Datetimes are naive UTC (see app/clock.py).
"""
from datetime import date, datetime
from typing import List, Optional

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(200), unique=True)

    accounts: Mapped[List["Account"]] = relationship(back_populates="customer")


class Account(Base):
    """A credit card account. One account can have several cards (physical and virtual)."""

    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    nickname: Mapped[str] = mapped_column(String(80), default="Card account")
    credit_limit_cents: Mapped[int] = mapped_column(Integer)
    apr_bps: Mapped[int] = mapped_column(Integer)          # 2499 = 24.99% APR
    statement_day: Mapped[int] = mapped_column(Integer)    # 1-28: the day each statement closes
    status: Mapped[str] = mapped_column(String(20), default="active")  # active | closed
    opened_at: Mapped[datetime] = mapped_column(DateTime)

    customer: Mapped[Customer] = relationship(back_populates="accounts")
    cards: Mapped[List["Card"]] = relationship(back_populates="account")


class Card(Base):
    __tablename__ = "cards"

    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"))
    last4: Mapped[str] = mapped_column(String(4))
    kind: Mapped[str] = mapped_column(String(20), default="physical")  # physical | virtual
    status: Mapped[str] = mapped_column(String(20), default="active")  # active | frozen | closed
    created_at: Mapped[datetime] = mapped_column(DateTime)

    account: Mapped[Account] = relationship(back_populates="cards")


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), index=True)
    card_id: Mapped[Optional[int]] = mapped_column(ForeignKey("cards.id"), nullable=True)
    kind: Mapped[str] = mapped_column(String(20), default="purchase")  # purchase | refund
    merchant: Mapped[str] = mapped_column(String(120))
    category: Mapped[str] = mapped_column(String(30), default="other")
    amount_cents: Mapped[int] = mapped_column(Integer)
    # pending: authorized, not settled yet | posted: settled | declined | reversed
    status: Mapped[str] = mapped_column(String(20))
    decline_reason: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    auth_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    idempotency_key: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    original_txn_id: Mapped[Optional[int]] = mapped_column(ForeignKey("transactions.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    posted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), index=True)
    amount_cents: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20))  # scheduled | completed | failed | cancelled
    source: Mapped[str] = mapped_column(String(20), default="manual")
    scheduled_for: Mapped[date] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


class Statement(Base):
    __tablename__ = "statements"

    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), index=True)
    period_start: Mapped[date] = mapped_column(Date)
    period_end: Mapped[date] = mapped_column(Date)
    opening_balance_cents: Mapped[int] = mapped_column(Integer)
    purchases_cents: Mapped[int] = mapped_column(Integer)
    credits_cents: Mapped[int] = mapped_column(Integer)
    payments_cents: Mapped[int] = mapped_column(Integer)
    interest_cents: Mapped[int] = mapped_column(Integer)
    fees_cents: Mapped[int] = mapped_column(Integer, default=0)
    closing_balance_cents: Mapped[int] = mapped_column(Integer)
    minimum_due_cents: Mapped[int] = mapped_column(Integer)
    due_date: Mapped[date] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime)


class Dispute(Base):
    __tablename__ = "disputes"

    id: Mapped[int] = mapped_column(primary_key=True)
    transaction_id: Mapped[int] = mapped_column(ForeignKey("transactions.id"), index=True)
    reason: Mapped[str] = mapped_column(String(200))
    status: Mapped[str] = mapped_column(String(20), default="open")  # open | won | lost
    created_at: Mapped[datetime] = mapped_column(DateTime)

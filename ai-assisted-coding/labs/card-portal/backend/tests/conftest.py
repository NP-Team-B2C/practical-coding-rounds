"""Shared fixtures.

- Each test gets a fresh in-memory SQLite database.
- The clock is frozen at FROZEN_NOW (2026-03-20 12:00 UTC) unless a test freezes it elsewhere.
- `client` is a FastAPI TestClient wired to the same database as `factory`, so rows created with
  the factory are visible through the API.
"""
from datetime import date, datetime, timedelta
from typing import Optional

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import clock
from app.db import get_session, init_db
from app.main import create_app
from app.models import Account, Card, Customer, Payment, Transaction

FROZEN_NOW = datetime(2026, 3, 20, 12, 0, 0)


@pytest.fixture
def engine():
    eng = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    init_db(eng)
    yield eng
    eng.dispose()


@pytest.fixture
def session_factory(engine):
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


@pytest.fixture
def session(session_factory):
    s = session_factory()
    yield s
    s.close()


@pytest.fixture(autouse=True)
def frozen_clock():
    clock.freeze(FROZEN_NOW)
    yield
    clock.unfreeze()


@pytest.fixture
def client(session_factory):
    app = create_app(init_db_on_startup=False)

    def override():
        s = session_factory()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_session] = override
    with TestClient(app) as c:
        yield c


class Factory:
    """Small helpers that create committed rows with sensible defaults."""

    def __init__(self, session):
        self.s = session
        self._n = 0

    def _next(self) -> int:
        self._n += 1
        return self._n

    def account(self, credit_limit_cents=500_000, apr_bps=2400, statement_day=15, status="active") -> Account:
        n = self._next()
        customer = Customer(name=f"Customer {n}", email=f"customer{n}@example.com")
        account = Account(customer=customer, nickname="Test account", credit_limit_cents=credit_limit_cents,
                          apr_bps=apr_bps, statement_day=statement_day, status=status,
                          opened_at=FROZEN_NOW - timedelta(days=365))
        self.s.add_all([customer, account])
        self.s.commit()
        return account

    def card(self, account: Account, status="active", kind="physical", last4="4821") -> Card:
        card = Card(account_id=account.id, last4=last4, kind=kind, status=status,
                    created_at=FROZEN_NOW - timedelta(days=30))
        self.s.add(card)
        self.s.commit()
        return card

    def purchase(self, account: Account, card: Optional[Card], amount_cents: int, merchant="Corner Cafe",
                 category="dining", status="posted", created_at: Optional[datetime] = None,
                 posted_at: Optional[datetime] = None) -> Transaction:
        created = created_at or FROZEN_NOW - timedelta(days=2)
        if status == "posted" and posted_at is None:
            posted_at = created
        txn = Transaction(account_id=account.id, card_id=card.id if card else None, kind="purchase",
                          merchant=merchant, category=category, amount_cents=amount_cents, status=status,
                          auth_id=f"auth-{self._next()}", created_at=created, posted_at=posted_at)
        self.s.add(txn)
        self.s.commit()
        return txn

    def payment(self, account: Account, amount_cents: int, completed_at: datetime) -> Payment:
        payment = Payment(account_id=account.id, amount_cents=amount_cents, status="completed", source="manual",
                          scheduled_for=completed_at.date(), created_at=completed_at, completed_at=completed_at)
        self.s.add(payment)
        self.s.commit()
        return payment


@pytest.fixture
def factory(session):
    return Factory(session)


def at(y: int, m: int, d: int, hh: int = 12, mm: int = 0) -> datetime:
    """Shorthand for a naive UTC datetime in tests."""
    return datetime(y, m, d, hh, mm)


def day(y: int, m: int, d: int) -> date:
    return date(y, m, d)

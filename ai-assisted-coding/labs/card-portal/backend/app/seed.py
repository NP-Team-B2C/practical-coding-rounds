"""Load demo data for local runs:  python -m app.seed

Deletes and recreates the local SQLite database (card_portal.db), then creates one customer with
a card account, two cards, about 75 days of activity, payments and the last two statements.
"""
import random
from datetime import timedelta

from app import clock
from app.db import Base, SessionLocal, engine, init_db
from app.models import Account, Card, Customer, Payment, Transaction
from app.services.statements import generate_statement
from app.utils.dates import add_months, latest_closing_date

MERCHANTS = [
    ("Blue Bottle Coffee", "dining"),
    ("Chipotle", "dining"),
    ("Trader Joe's", "groceries"),
    ("Whole Foods Market", "groceries"),
    ("Shell", "fuel"),
    ("Delta Air Lines", "travel"),
    ("AMC Theatres", "entertainment"),
    ("Netflix", "entertainment"),
    ("City Water & Power", "utilities"),
    ("Amazon", "other"),
    ("Target", "other"),
]


def run(seed: int = 7) -> None:
    Base.metadata.drop_all(engine)
    init_db()
    rng = random.Random(seed)
    session = SessionLocal()
    now = clock.now()

    customer = Customer(name="Jordan Lee", email="jordan.lee@example.com")
    account = Account(
        customer=customer,
        nickname="Lakeside Rewards Visa",
        credit_limit_cents=1_200_000,
        apr_bps=2499,
        statement_day=15,
        status="active",
        opened_at=now - timedelta(days=400),
    )
    physical = Card(account=account, last4="4821", kind="physical", status="active", created_at=now - timedelta(days=400))
    virtual = Card(account=account, last4="7302", kind="virtual", status="active", created_at=now - timedelta(days=90))
    session.add_all([customer, account, physical, virtual])
    session.flush()

    posted = []
    for days_ago in range(75, 1, -1):
        for _ in range(rng.randint(0, 2)):
            merchant, category = rng.choice(MERCHANTS)
            created = now - timedelta(days=days_ago, hours=rng.randint(0, 20))
            txn = Transaction(
                account_id=account.id,
                card_id=rng.choice([physical.id, virtual.id]),
                kind="purchase",
                merchant=merchant,
                category=category,
                amount_cents=rng.randint(350, 12_000),
                status="posted",
                auth_id=f"seed-{len(posted) + 1}",
                created_at=created,
                posted_at=created + timedelta(days=1),
            )
            posted.append(txn)
    session.add_all(posted)
    session.flush()

    original = posted[len(posted) // 2]
    session.add(Transaction(
        account_id=account.id, card_id=original.card_id, kind="refund", merchant=original.merchant,
        category=original.category, amount_cents=-(original.amount_cents // 2), status="posted",
        idempotency_key="seed-refund-1", original_txn_id=original.id,
        created_at=original.posted_at + timedelta(days=3), posted_at=original.posted_at + timedelta(days=3),
    ))
    for i, (merchant, category, cents) in enumerate([("Blue Bottle Coffee", "dining", 675), ("Shell", "fuel", 4210)]):
        session.add(Transaction(
            account_id=account.id, card_id=physical.id, kind="purchase", merchant=merchant, category=category,
            amount_cents=cents, status="pending", auth_id=f"seed-pending-{i}", created_at=now - timedelta(hours=3 + i),
        ))
    session.add(Transaction(
        account_id=account.id, card_id=virtual.id, kind="purchase", merchant="LuckySpin Casino", category="gambling",
        amount_cents=25_000, status="declined", decline_reason="insufficient_credit", auth_id="seed-declined-1",
        created_at=now - timedelta(days=5),
    ))

    last_close = latest_closing_date(account.statement_day, now.date())
    for months_back, cents in ((2, 150_000), (1, 180_000)):
        paid_on = add_months(last_close, -months_back) + timedelta(days=20)
        if paid_on <= now.date():
            paid_at = now.replace(year=paid_on.year, month=paid_on.month, day=paid_on.day)
            session.add(Payment(account_id=account.id, amount_cents=cents, status="completed", source="manual",
                                scheduled_for=paid_on, created_at=paid_at, completed_at=paid_at))
    session.commit()

    for closing in (add_months(last_close, -1), last_close):
        generate_statement(session, account.id, closing)
    session.close()
    print(f"Seeded customer {customer.id} with account {account.id} ({len(posted)} posted purchases).")


if __name__ == "__main__":
    run()

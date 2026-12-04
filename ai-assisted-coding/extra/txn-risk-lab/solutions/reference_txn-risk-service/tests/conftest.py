import os
import sys
from datetime import datetime, timedelta

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from riskservice.models import Transaction  # noqa: E402
from riskservice.service import RiskService, load_config  # noqa: E402

BASE = datetime(2026, 11, 2, 14, 0, 0)


def make_txn(i, account="A1", amount=40.0, minutes=0, category="grocery", merchant="M1",
             channel="card_present", country="US"):
    return Transaction(txn_id=f"T{account}-{i}", account_id=account, amount=amount, merchant_id=merchant,
                       merchant_category=category, timestamp=BASE + timedelta(minutes=minutes),
                       channel=channel, country=country)


@pytest.fixture
def config():
    return load_config()


@pytest.fixture
def service(config):
    return RiskService(config=config)


@pytest.fixture
def seasoned_account(service):
    """Account A1 with 20 ordinary grocery purchases spread over the previous 20 days."""
    for i in range(20):
        service.store.add(make_txn(i, amount=35.0 + (i % 5) * 4, minutes=-(20 - i) * 24 * 60, merchant=f"G{i % 3}"))
    return service

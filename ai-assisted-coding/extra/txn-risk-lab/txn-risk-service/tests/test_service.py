from conftest import make_txn

from riskservice.api import handle


def test_ordinary_purchase_is_approved(seasoned_account):
    d = seasoned_account.score_transaction(make_txn(100, amount=42.0))
    assert d.action == "approve"


def test_new_customer_first_purchase_approved(service):
    d = service.score_transaction(make_txn(1, account="NEW1", amount=60.0, category="restaurants"))
    assert d.action == "approve", d


def test_gift_card_spike_online_is_declined(seasoned_account):
    d = seasoned_account.score_transaction(make_txn(101, amount=900.0, category="gift_cards", channel="card_not_present"))
    assert d.action == "decline"


def test_idempotent_retry_same_decision(seasoned_account):
    t = make_txn(102, amount=55.0)
    assert seasoned_account.score_transaction(t) is seasoned_account.score_transaction(t)


def test_different_accounts_same_merchant_amount_not_shared(service):
    a = service.score_transaction(make_txn(1, account="X1", amount=4.5, merchant="COFFEE"))
    b = service.score_transaction(make_txn(1, account="X2", amount=4.5, merchant="COFFEE"))
    assert b.account_id == "X2" and b.txn_id != a.txn_id


def test_api_rejects_bad_amount(service):
    code, body = handle(service, "POST", "/score", b'{"txn_id": "1", "account_id": "A", "amount": "abc", '
                                                    b'"merchant_id": "M", "merchant_category": "grocery", '
                                                    b'"timestamp": "2026-11-02T14:00:00"}')
    assert code == 400


def test_api_health(service):
    code, body = handle(service, "GET", "/health", b"")
    assert code == 200 and body["status"] == "ok"

from riskservice.rules import evaluate_rules
from conftest import make_txn


def feats(count=0, changed=0):
    return {"txn_count_10m": float(count), "country_changed": float(changed)}


def test_blocked_category(config):
    hits = evaluate_rules(make_txn(1, category="gambling_offshore"), feats(), config["rules"])
    assert "BLOCKED_CATEGORY" in hits


def test_velocity_quiet_on_fourth_transaction(config):
    # 3 prior transactions in the window: this is the 4th, so no velocity hit.
    assert "VELOCITY" not in evaluate_rules(make_txn(1), feats(count=3), config["rules"])


def test_velocity_fires_on_fifth_transaction(config):
    # 4 prior transactions in the window: this is the 5th, so VELOCITY must fire (velocity_max = 5).
    assert "VELOCITY" in evaluate_rules(make_txn(1), feats(count=4), config["rules"])


def test_geo_jump_needs_recent_activity(config):
    assert "GEO_JUMP" in evaluate_rules(make_txn(1, country="GB"), feats(count=1, changed=1), config["rules"])
    assert "GEO_JUMP" not in evaluate_rules(make_txn(1, country="GB"), feats(count=0, changed=1), config["rules"])

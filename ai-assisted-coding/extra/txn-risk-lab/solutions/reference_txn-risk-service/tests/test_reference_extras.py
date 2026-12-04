"""Tests added with the reference solutions for FEAT-201..204 and PERF-301."""
import json
import random
from datetime import timedelta

import pytest
from conftest import BASE, make_txn

from riskservice.api import handle
from riskservice.features import assemble, build_features
from riskservice.monitoring import amount_drift_report, population_stability_index
from riskservice.scoring import thresholds_for, top_reasons
from riskservice.store import TransactionStore


# PERF-301: the fast path must give exactly the features the slow (training) path gives.
def test_fast_path_matches_slow_path(config):
    rng = random.Random(7)
    store = TransactionStore()
    txns = [make_txn(i, account="P", amount=round(rng.uniform(1, 400), 2), minutes=rng.randint(-5000, 0),
                     country=rng.choice(["US", "US", "US", "CA"])) for i in range(300)]
    for t in txns:
        store.add(t)  # includes out-of-order arrivals
    for probe_minute in (-4000, -1000, -3, 0, 5):
        probe = make_txn(999, account="P", amount=120.0, minutes=probe_minute)
        hist = store.history("P", before=probe.timestamp)
        slow = build_features(probe, hist, config["merchant_risk"])
        n, mean, std = store.amount_stats("P", before=probe.timestamp)
        recent = store.recent("P", since=probe.timestamp - timedelta(minutes=10), before=probe.timestamp)
        fast = assemble(probe, n, mean, std, recent, store.last_before("P", probe.timestamp), config["merchant_risk"])
        assert fast.keys() == slow.keys()
        for k in fast:
            assert fast[k] == pytest.approx(slow[k], abs=1e-6), k


# FEAT-201
def test_category_override_and_fallback(config):
    assert thresholds_for("travel", config) == {"review": 0.30, "decline": 0.85}
    assert thresholds_for("grocery", config) == config["thresholds"]
    assert "travel" in config["category_thresholds"]  # config itself not mutated
    assert config["thresholds"]["decline"] == 0.70


def test_invalid_override_rejected(config):
    bad = dict(config, category_thresholds={"x": {"review": 0.9, "decline": 0.5}})
    with pytest.raises(ValueError):
        thresholds_for("x", bad)


# FEAT-202
def test_top_reasons_positive_only_and_deterministic(config):
    feats = {"amount_z": 3.0, "merchant_risk": 0.9, "card_not_present": 1.0, "night_time": 0.0,
             "is_new_account": 0.0, "txn_count_10m": 0.0, "foreign": 0.0, "country_changed": 0.0}
    reasons = top_reasons(feats, config["weights"])
    assert [r for r, _ in reasons] == ["AMOUNT_UNUSUAL_FOR_ACCOUNT", "HIGH_RISK_MERCHANT_CATEGORY", "CARD_NOT_PRESENT"]
    feats["amount_z"] = -2.0
    assert "AMOUNT_UNUSUAL_FOR_ACCOUNT" not in [r for r, _ in top_reasons(feats, config["weights"])]


# FEAT-203
def _item(i, account="B1", minutes=0, amount=20.0):
    return {"txn_id": f"b{i}", "account_id": account, "amount": amount, "merchant_id": "M", "merchant_category": "grocery",
            "timestamp": (BASE + timedelta(minutes=minutes)).isoformat()}


def test_batch_partial_failure_and_order(service):
    items = [_item(1, minutes=3), {"txn_id": "bad"}, _item(2, minutes=1)]
    code, body = handle(service, "POST", "/score/batch", json.dumps({"transactions": items}).encode())
    assert code == 200 and body["errors"] == 1
    assert [r["index"] for r in body["results"]] == [0, 1, 2]
    assert "error" in body["results"][1]


def test_batch_velocity_sees_earlier_items(service):
    items = [_item(i, minutes=i) for i in range(5)]  # five in five minutes, sent in reverse order
    code, body = handle(service, "POST", "/score/batch", json.dumps({"transactions": items[::-1]}).encode())
    fifth = [r for r in body["results"] if r["decision"]["txn_id"] == "b4"][0]
    assert "VELOCITY" in fifth["decision"]["rule_hits"]


def test_batch_limits(service):
    code, _ = handle(service, "POST", "/score/batch", json.dumps({"transactions": [_item(i) for i in range(101)]}).encode())
    assert code == 413
    code, _ = handle(service, "POST", "/score/batch", b"[1, 2]")
    assert code == 400


# FEAT-204
def test_psi_identical_is_zero():
    assert population_stability_index([0.5, 0.5], [0.5, 0.5]) == pytest.approx(0.0)


def test_psi_handles_empty_bins_and_alerts(config):
    report = amount_drift_report([900.0] * 50 + [5.0] * 50, config["drift"])
    assert report["alert"] is True and report["psi"] > 0.2


def test_psi_stable_sample_no_alert(config):
    edges, shares = config["drift"]["amount_edges"], config["drift"]["baseline_shares"]
    sample = []
    for lo, hi, s in zip(edges, edges[1:], shares):
        hi = min(hi, 2000)
        sample += [lo + (hi - lo) * (k + 0.5) / int(s * 1000) for k in range(int(s * 1000))]
    assert amount_drift_report(sample, config["drift"])["alert"] is False

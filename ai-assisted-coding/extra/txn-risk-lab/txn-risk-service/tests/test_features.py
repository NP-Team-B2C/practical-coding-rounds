from conftest import make_txn

from riskservice.features import MAX_Z, amount_zscore, build_features, txn_count_in_window


def test_zscore_typical_amount_is_small():
    hist = [30, 35, 40, 45, 50, 40, 38]
    assert abs(amount_zscore(41, hist)) < 0.5


def test_zscore_is_capped():
    hist = [10, 11, 9, 10, 12, 10]
    assert amount_zscore(5000, hist) == MAX_Z


def test_cold_start_zscore_is_neutral():
    # Fewer than MIN_HISTORY prior transactions: neutral amount signal.
    assert amount_zscore(250.0, []) == 0.0
    assert amount_zscore(250.0, [20.0, 25.0]) == 0.0


def test_window_counts_prior_only():
    hist = [make_txn(i, minutes=-i) for i in range(1, 4)]  # 1, 2, 3 minutes ago
    now = make_txn(99).timestamp
    assert txn_count_in_window(hist, now, 10) == 3
    assert txn_count_in_window(hist, now, 2) == 2


def test_build_features_keys(config):
    feats = build_features(make_txn(1), [], config["merchant_risk"])
    assert set(feats) == set(config["weights"])

"""Latency benchmark for PERF-301. Run: python bench.py"""
import time
from datetime import datetime, timedelta

from riskservice.models import Transaction
from riskservice.service import RiskService

BASE = datetime(2026, 1, 1)


def main(history_size: int = 20000, calls: int = 500) -> None:
    svc = RiskService()
    for i in range(history_size):
        svc.store.add(Transaction(f"H{i}", "BIG", 20 + i % 50, f"M{i % 40}", "grocery", BASE + timedelta(minutes=i)))
    start = time.perf_counter()
    for j in range(calls):
        svc.score_transaction(Transaction(f"N{j}", "BIG", 45.0 + j * 0.01, f"M{j % 40}", "grocery",
                                          BASE + timedelta(minutes=history_size + j)))
    ms = (time.perf_counter() - start) * 1000 / calls
    print(f"history={history_size} calls={calls} mean latency={ms:.2f} ms per decision")


if __name__ == "__main__":
    main()

"""Minimal JSON HTTP API using only the standard library.

Run:  python -m riskservice.api   (listens on http://127.0.0.1:8080)
POST /score   body: one transaction object (see parse_txn)
GET  /health
"""
from __future__ import annotations

import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Tuple

from .models import Transaction
from .service import RiskService

REQUIRED = ("txn_id", "account_id", "amount", "merchant_id", "merchant_category", "timestamp")


class ValidationError(ValueError):
    pass


def parse_txn(payload: dict) -> Transaction:
    missing = [k for k in REQUIRED if k not in payload]
    if missing:
        raise ValidationError(f"missing fields: {missing}")
    try:
        amount = float(payload["amount"])
    except (TypeError, ValueError):
        raise ValidationError("amount must be a number")
    if amount <= 0:
        raise ValidationError("amount must be positive")
    return Transaction(
        txn_id=str(payload["txn_id"]),
        account_id=str(payload["account_id"]),
        amount=amount,
        merchant_id=str(payload["merchant_id"]),
        merchant_category=str(payload["merchant_category"]),
        timestamp=datetime.fromisoformat(payload["timestamp"]),
        channel=payload.get("channel", "card_present"),
        country=payload.get("country", "US"),
    )


def handle(service: RiskService, method: str, path: str, body: bytes) -> Tuple[int, dict]:
    """Pure function behind the HTTP handler, so it can be unit-tested without a socket."""
    if method == "GET" and path == "/health":
        return 200, {"status": "ok", "model_version": service.config["version"]}
    if method == "POST" and path == "/score":
        try:
            txn = parse_txn(json.loads(body or b"{}"))
        except (ValidationError, json.JSONDecodeError) as e:
            return 400, {"error": str(e)}
        return 200, service.score_transaction(txn).to_dict()
    if method == "POST" and path == "/score/batch":
        return _score_batch(service, body)
    return 404, {"error": "not found"}


MAX_BATCH = 100


def _score_batch(service: RiskService, body: bytes) -> Tuple[int, dict]:
    """FEAT-203: score up to MAX_BATCH transactions; bad items fail individually, not the whole batch.

    Items are scored in timestamp order so earlier transactions in the same batch count towards
    velocity for later ones; results come back in the caller's order with their input index.
    """
    try:
        payload = json.loads(body or b"{}")
    except json.JSONDecodeError as e:
        return 400, {"error": str(e)}
    items = payload.get("transactions") if isinstance(payload, dict) else None
    if not isinstance(items, list):
        return 400, {"error": "body must be {\"transactions\": [...]}"}
    if len(items) > MAX_BATCH:
        return 413, {"error": f"at most {MAX_BATCH} transactions per batch"}
    results: list = [None] * len(items)
    parsed = []
    for i, item in enumerate(items):
        try:
            parsed.append((i, parse_txn(item if isinstance(item, dict) else {})))
        except (ValidationError, ValueError) as e:
            results[i] = {"index": i, "error": str(e)}
    for i, txn in sorted(parsed, key=lambda x: x[1].timestamp):
        results[i] = {"index": i, "decision": service.score_transaction(txn).to_dict()}
    return 200, {"results": results, "errors": sum(1 for r in results if "error" in r)}


def make_handler(service: RiskService):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, code: int, obj: dict) -> None:
            data = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):  # noqa: N802
            self._send(*handle(service, "GET", self.path, b""))

        def do_POST(self):  # noqa: N802
            n = int(self.headers.get("Content-Length", 0))
            self._send(*handle(service, "POST", self.path, self.rfile.read(n)))

    return Handler


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8080), make_handler(RiskService())).serve_forever()

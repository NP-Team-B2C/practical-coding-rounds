"""Reference answers for Mock 1. Run: python solution/solution.py (from the mock's folder)."""
import calendar
import csv
import os
import sys
from datetime import date, timedelta
from typing import Tuple

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from virtual_card import Txn, VirtualCard, authorize as authorize_buggy  # noqa: E402


# ---------- Stage 3: corrected rule implementation ----------
def authorize(card: VirtualCard, txn: Txn) -> Tuple[bool, str]:
    if txn.amount <= 0:                                    # R5 (zero-dollar checks: see interviewer notes)
        return False, "INVALID_AMOUNT"
    if card.status != "active":                            # fix A: paused cards decline too
        return False, "CARD_INACTIVE"
    last_day = calendar.monthrange(card.exp_year, card.exp_month)[1]
    if txn.txn_date > date(card.exp_year, card.exp_month, last_day):  # fix B: valid through month end
        return False, "EXPIRED"
    if card.locked_merchant is not None and card.locked_merchant != txn.merchant_id:  # fix D: lock on ID
        return False, "MERCHANT_LOCKED"
    month = txn.txn_date.strftime("%Y-%m")
    already = card.spent.get(month, 0.0)
    if card.monthly_limit is not None and already + txn.amount > card.monthly_limit:  # fix C: cumulative
        return False, "LIMIT_EXCEEDED"
    if card.locked_merchant is None:
        card.locked_merchant = txn.merchant_id
    card.spent[month] = round(already + txn.amount, 2)
    return True, "APPROVED"


# ---------- Stage 4: the similar method ----------
def authorize_recurring(card: VirtualCard, txn: Txn, history: list,
                        tolerance: float = 0.10, min_gap_days: int = 25) -> Tuple[bool, str]:
    """Subscription VCN: same merchant ID, amount within +/-10% of the last approved charge,
    and at least 25 days since it. The first charge sets the baseline. `history` holds this
    card's approved Txn objects in time order; the caller appends on approval."""
    ok, reason = authorize(VirtualCard(card.vcn_id, card.status, card.exp_month, card.exp_year, None,
                                       card.locked_merchant, dict(card.spent)), txn)
    if not ok:
        return ok, reason
    if history:
        last = history[-1]
        if txn.merchant_id != last.merchant_id:
            return False, "MERCHANT_LOCKED"
        if abs(txn.amount - last.amount) > tolerance * last.amount:
            return False, "AMOUNT_CHANGED"
        if (txn.txn_date - last.txn_date) < timedelta(days=min_gap_days):
            return False, "TOO_SOON"
    if card.locked_merchant is None:
        card.locked_merchant = txn.merchant_id
    return True, "APPROVED"


def trace(fn):
    card = VirtualCard("vcn-1", "active", 11, 2026, 50.0)
    txns = [
        Txn(date(2026, 11, 3), "M100", "NETFLIX.COM", 15.49),
        Txn(date(2026, 11, 10), "M200", "SPOTIFY", 11.99),
        Txn(date(2026, 11, 20), "M100", "NETFLIX.COM", 20.00),
        Txn(date(2026, 11, 25), "M100", "NETFLIX.COM *ADD-ON", 5.00),
        Txn(date(2026, 11, 29), "M100", "NETFLIX.COM", 20.00),
        Txn(date(2027, 1, 5), "M100", "NETFLIX.COM", 15.49),
    ]
    out = [fn(card, t) for t in txns]
    paused = VirtualCard("vcn-2", "paused", 12, 2027, None)
    out.append(fn(paused, Txn(date(2026, 11, 5), "M300", "DOORDASH", 32.10)))
    return out


# ---------- Stage 5 and 6: economics ----------
def economics(path: str, vcn_fraud_bps: float = 2.0, servicing_per_case: float = 35.0,
              avg_fraud_txn: float = 210.0, run_cost_per_user_month: float = 0.15, build_cost: float = 6_000_000):
    rows = list(csv.DictReader(open(path)))
    total_spend = total_bps_spend = 0.0
    seg = []
    for r in rows:
        users, cnp, share, bps = int(r["active_users"]), float(r["cnp_spend_per_user"]), float(r["vcn_share"]), float(r["baseline_fraud_bps"])
        spend = users * cnp * share
        loss_avoided = spend * (bps - vcn_fraud_bps) / 10_000
        servicing = loss_avoided / avg_fraud_txn * servicing_per_case
        benefit = loss_avoided + servicing
        cost = users * run_cost_per_user_month * 12
        seg.append((r["segment"], users, spend, loss_avoided, servicing, benefit, cost, benefit - cost))
        total_spend += spend
        total_bps_spend += spend * bps
    return seg, total_bps_spend / total_spend, build_cost


if __name__ == "__main__":
    labels = ["T1", "T2", "T3", "T4", "T5", "T6", "T7 (paused card)"]
    print("Stage 2 trace (buggy code vs rules):")
    for lab, b, c in zip(labels, trace(authorize_buggy), trace(authorize)):
        print(f"  {lab:18s} buggy={b}  correct={c}")
    seg, wavg_bps, build = economics(os.path.join(os.path.dirname(__file__), "..", "data", "vcn_segments.csv"))
    print(f"\nWeighted average baseline fraud rate on VCN spend: {wavg_bps:.2f} bps")
    tot = [0.0] * 6
    for name, users, spend, loss, serv, ben, cost, net in seg:
        print(f"  {name:24s} spend=${spend/1e6:,.1f}M loss_avoided=${loss/1e6:,.3f}M servicing=${serv/1e6:,.3f}M "
              f"benefit=${ben/1e6:,.3f}M run_cost=${cost/1e6:,.3f}M net=${net/1e6:,.3f}M")
        for i, v in enumerate((spend, loss, serv, ben, cost, net)):
            tot[i] += v
    print(f"  {'ALL':24s} spend=${tot[0]/1e6:,.1f}M benefit=${tot[3]/1e6:,.3f}M run_cost=${tot[4]/1e6:,.3f}M "
          f"net=${tot[5]/1e6:,.3f}M payback={build/tot[5]:.2f} years")
    heavy = seg[0]
    print(f"  Heavy-online only: net=${heavy[7]/1e6:,.3f}M/yr payback={build/heavy[7]:.2f} years")
    print(f"  Break-even run cost per heavy user per month: ${(seg[0][5]/seg[0][1])/12:.3f}")

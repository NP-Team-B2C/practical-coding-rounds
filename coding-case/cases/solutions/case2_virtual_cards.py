"""
Case 2 - Virtual card numbers: apply the rules, trace the code, debug, extend
-----------------------------------------------------------------------------
PRACTICE RULES ONLY. The rule sheet, card numbers and merchants are invented
for practice; they are not any card issuer's real authorization logic.
"""
from collections import deque
from datetime import date, datetime, timedelta
from decimal import Decimal
import random
import time

SINGLE_USE, MERCHANT_LOCKED, GENERAL_USE = "1", "2", "3"
VALID_TYPES = {SINGLE_USE, MERCHANT_LOCKED, GENERAL_USE}
TYPE_DIGIT_INDEX = 6            # 7th digit (1-indexed) holds the card type


# ---------------------------------------------------------------- helpers
def luhn_ok(number):
    """Luhn checksum, read RIGHT to left: double every second digit."""
    total = 0
    for i, ch in enumerate(reversed(number)):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def luhn_steps(number):
    """Rows for a by-hand Luhn table: (position from right, digit, doubled?, value)."""
    rows = []
    for i, ch in enumerate(reversed(number)):
        d = int(ch)
        doubled = i % 2 == 1
        v = d * 2 - 9 if doubled and d * 2 > 9 else (d * 2 if doubled else d)
        rows.append((i + 1, d, doubled, v))
    return rows


def to_cents(amount):
    """Money as integer cents. Decimal(str(x)) avoids binary float drift."""
    return int((Decimal(str(amount)) * 100).quantize(Decimal("1")))


def parse_expiry(mm_yy):
    """'03/27' -> (2027, 3) so it can be compared with (year, month)."""
    month, year = mm_yy.split("/")
    return 2000 + int(year), int(month)


def with_check_digit(body):
    """Append the Luhn check digit (used only to build the practice data)."""
    for d in "0123456789":
        if luhn_ok(body + d):
            return body + d
    raise ValueError(body)


# ---------------------------------------------------------------- data
C1 = "9001232246813579"   # merchant-locked (type digit 2)
C2 = "9001231357924688"   # single-use      (type digit 1)
C3 = "9001233512349876"   # general-use     (type digit 3), expired
C4 = "9001233512349886"   # C3 with one digit mistyped -> fails the checksum
C5 = "9001237111122220"   # type digit 7 does not exist
C6 = "9001232202020201"   # merchant-locked, but the customer LOCKED it
C7 = "9001233386420977"   # general-use, valid


def load_cards():
    """Fresh copy of the card file every run (state changes as we approve)."""
    return {
        C1: {"status": "active", "expiry": "12/27", "limit": 100.00},
        C2: {"status": "active", "expiry": "12/26", "limit": 100.00},
        C3: {"status": "active", "expiry": "11/26", "limit": None},
        C6: {"status": "locked", "expiry": "12/28", "limit": None},
        C7: {"status": "active", "expiry": "03/27", "limit": None},
    }


TRANSACTIONS = [
    {"id": "T01", "card": C1, "merchant": "StreamCo",  "amount": 55.50,  "date": "2026-12-01"},
    {"id": "T02", "card": C1, "merchant": "ShopMart",  "amount": 9.99,   "date": "2026-12-02"},
    {"id": "T03", "card": C1, "merchant": "StreamCo",  "amount": 42.02,  "date": "2026-12-03"},
    {"id": "T04", "card": C1, "merchant": "StreamCo",  "amount": 2.48,   "date": "2026-12-04"},
    {"id": "T05", "card": C1, "merchant": "StreamCo",  "amount": 0.01,   "date": "2026-12-05"},
    {"id": "T06", "card": C2, "merchant": "ShopMart",  "amount": 120.00, "date": "2026-12-05"},
    {"id": "T07", "card": C2, "merchant": "ShopMart",  "amount": 95.00,  "date": "2026-12-06"},
    {"id": "T08", "card": C2, "merchant": "ShopMart",  "amount": 10.00,  "date": "2026-12-07"},
    {"id": "T09", "card": C3, "merchant": "BookHub",   "amount": 40.00,  "date": "2026-12-08"},
    {"id": "T10", "card": C4, "merchant": "GameStore", "amount": 60.00,  "date": "2026-12-09"},
    {"id": "T11", "card": C5, "merchant": "RideNow",   "amount": 12.00,  "date": "2026-12-10"},
    {"id": "T12", "card": C6, "merchant": "TicketPro", "amount": 80.00,  "date": "2026-12-11"},
    {"id": "T13", "card": "90012345", "merchant": "BookHub", "amount": 5.00, "date": "2026-12-12"},
    {"id": "T14", "card": C7, "merchant": "BookHub",   "amount": 25.00,  "date": "2026-12-14"},
]

EXPECTED = {   # worked out BY HAND from the rule sheet before reading any code
    "T01": "APPROVE", "T02": "WRONG_MERCHANT", "T03": "APPROVE", "T04": "APPROVE",
    "T05": "OVER_LIMIT", "T06": "OVER_LIMIT", "T07": "APPROVE", "T08": "ALREADY_USED",
    "T09": "EXPIRED", "T10": "BAD_CHECKSUM", "T11": "BAD_TYPE", "T12": "CARD_LOCKED",
    "T13": "BAD_FORMAT", "T14": "APPROVE",
}


# ------------------------------------------------- code as handed to you
def luhn_ok_v1(number):
    total = 0
    for i, ch in enumerate(number):
        d = int(ch)
        if i % 2 == 0:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def authorize_v1(txn, cards):
    number = txn["card"]
    if len(number) != 16 or not number.isdigit():
        return "BAD_FORMAT"
    if not luhn_ok_v1(number):
        return "BAD_CHECKSUM"
    card_type = number[7]                         # 7th digit = card type
    if card_type not in ("1", "2", "3"):
        return "BAD_TYPE"
    card = cards.get(number)
    if card is None:
        return "UNKNOWN_CARD"
    if card["status"] == "locked" and card["status"] == "deleted":
        return "CARD_LOCKED"
    txn_mm_yy = txn["date"][5:7] + "/" + txn["date"][2:4]   # -> "12/26"
    if txn_mm_yy > card["expiry"]:
        return "EXPIRED"
    card["uses"] = card.get("uses", 0) + 1
    if card_type == "1" and card["uses"] > 1:
        return "ALREADY_USED"
    if card_type == "2":
        if card.get("merchant") is None:
            card["merchant"] = txn["merchant"]
        elif card["merchant"] != txn["merchant"]:
            return "WRONG_MERCHANT"
    spent = card.get("spent", 0.0)
    if card["limit"] is not None and spent + txn["amount"] >= card["limit"]:
        return "OVER_LIMIT"
    card["spent"] = spent + txn["amount"]
    return "APPROVE"


# ------------------------------------------------- fixed implementation
def authorize(txn, cards):
    """Return 'APPROVE' or the reason code of the FIRST rule that fails."""
    number = txn["card"]
    if len(number) != 16 or not number.isdigit():             # R1 format
        return "BAD_FORMAT"
    if not luhn_ok(number):                                   # R2 checksum
        return "BAD_CHECKSUM"
    card_type = number[TYPE_DIGIT_INDEX]                      # R3 type digit
    if card_type not in VALID_TYPES:
        return "BAD_TYPE"
    card = cards.get(number)                                  # O(1) lookup
    if card is None:
        return "UNKNOWN_CARD"
    if card["status"] in ("locked", "deleted"):               # R4 status
        return "CARD_LOCKED"
    txn_day = date.fromisoformat(txn["date"])
    if (txn_day.year, txn_day.month) > parse_expiry(card["expiry"]):   # R5
        return "EXPIRED"
    if card_type == SINGLE_USE and card.get("uses", 0) >= 1:  # R6 single use
        return "ALREADY_USED"
    bound = card.get("merchant")
    if card_type == MERCHANT_LOCKED and bound not in (None, txn["merchant"]):
        return "WRONG_MERCHANT"                               # R7 merchant lock
    amount = to_cents(txn["amount"])
    spent = card.get("spent_cents", 0)
    limit = None if card["limit"] is None else to_cents(card["limit"])
    if limit is not None and spent + amount > limit:          # R8 limit
        return "OVER_LIMIT"

    # Every rule passed: only NOW do we change the card's state.
    card["uses"] = card.get("uses", 0) + 1
    card["spent_cents"] = spent + amount
    if card_type == MERCHANT_LOCKED and bound is None:
        card["merchant"] = txn["merchant"]
    return "APPROVE"


def run(authorizer, label):
    cards = load_cards()
    results = {t["id"]: authorizer(t, cards) for t in TRANSACTIONS}
    misses = [k for k in results if results[k] != EXPECTED[k]]
    print(f"--- {label}: {len(TRANSACTIONS) - len(misses)}/{len(TRANSACTIONS)} match")
    for k in misses:
        print(f"    {k}: got {results[k]:<14} expected {EXPECTED[k]}")
    return results


def _authorize_v1_b1_fixed(txn, cards):
    """Replay helper: the given code with ONLY bug B1 (type-digit index) fixed."""
    number = txn["card"]
    if len(number) != 16 or not number.isdigit():
        return "BAD_FORMAT"
    if not luhn_ok_v1(number):
        return "BAD_CHECKSUM"
    card_type = number[6]                         # B1 fixed, nothing else
    if card_type not in ("1", "2", "3"):
        return "BAD_TYPE"
    card = cards.get(number)
    if card is None:
        return "UNKNOWN_CARD"
    if card["status"] == "locked" and card["status"] == "deleted":
        return "CARD_LOCKED"
    txn_mm_yy = txn["date"][5:7] + "/" + txn["date"][2:4]   # -> "12/26"
    if txn_mm_yy > card["expiry"]:
        return "EXPIRED"
    card["uses"] = card.get("uses", 0) + 1
    if card_type == "1" and card["uses"] > 1:
        return "ALREADY_USED"
    if card_type == "2":
        if card.get("merchant") is None:
            card["merchant"] = txn["merchant"]
        elif card["merchant"] != txn["merchant"]:
            return "WRONG_MERCHANT"
    spent = card.get("spent", 0.0)
    if card["limit"] is not None and spent + txn["amount"] >= card["limit"]:
        return "OVER_LIMIT"
    card["spent"] = spent + txn["amount"]
    return "APPROVE"


# ------------------------------------------------- extension: 15-digit cards
TYPE_INDEX_BY_LENGTH = {16: 6, 15: 5}   # new partner cards: type is the 6th digit


def card_type_of(number):
    """Type digit for any supported length, or None if the length is unsupported."""
    idx = TYPE_INDEX_BY_LENGTH.get(len(number))
    return None if idx is None else number[idx]


def authorize_v3(txn, cards):
    number = txn["card"]
    if len(number) not in TYPE_INDEX_BY_LENGTH or not number.isdigit():
        return "BAD_FORMAT"
    if not luhn_ok(number):          # right-to-left Luhn works for ANY length
        return "BAD_CHECKSUM"
    card_type = card_type_of(number)
    # ... rules R3-R8 continue exactly as in authorize() ...
    return _rules_after_type_check(txn, cards, number, card_type)


def _rules_after_type_check(txn, cards, number, card_type):
    if card_type not in VALID_TYPES:
        return "BAD_TYPE"
    card = cards.get(number)
    if card is None:
        return "UNKNOWN_CARD"
    if card["status"] in ("locked", "deleted"):
        return "CARD_LOCKED"
    txn_day = date.fromisoformat(txn["date"])
    if (txn_day.year, txn_day.month) > parse_expiry(card["expiry"]):
        return "EXPIRED"
    if card_type == SINGLE_USE and card.get("uses", 0) >= 1:
        return "ALREADY_USED"
    bound = card.get("merchant")
    if card_type == MERCHANT_LOCKED and bound not in (None, txn["merchant"]):
        return "WRONG_MERCHANT"
    amount = to_cents(txn["amount"])
    spent = card.get("spent_cents", 0)
    limit = None if card["limit"] is None else to_cents(card["limit"])
    if limit is not None and spent + amount > limit:
        return "OVER_LIMIT"
    card["uses"] = card.get("uses", 0) + 1
    card["spent_cents"] = spent + amount
    if card_type == MERCHANT_LOCKED and bound is None:
        card["merchant"] = txn["merchant"]
    return "APPROVE"


# ------------------------------------------------- stretch: velocity rule
class VelocityGuard:
    """Decline if a card already has `max_approvals` approvals in the last 24h."""

    def __init__(self, max_approvals=3, window=timedelta(hours=24)):
        self.max_approvals = max_approvals
        self.window = window
        self.recent = {}                       # card -> deque of approval times

    def allows(self, card, ts):
        q = self.recent.setdefault(card, deque())
        while q and ts - q[0] >= self.window:  # drop approvals older than 24h
            q.popleft()
        return len(q) < self.max_approvals

    def record(self, card, ts):
        self.recent.setdefault(card, deque()).append(ts)


# ------------------------------------------------- business value of the feature
ELIGIBLE_CUSTOMERS = 10_000_000

def benefit_per_adopter(cnp_spend=5_000, share_on_vcn=0.50, fraud_rate=0.0010,
                        fraud_cut=0.80, reissue_rate=0.02, reissue_cost=15.0,
                        extra_spend=300, margin_on_spend=0.010):
    """Annual $ benefit per customer who adopts virtual cards."""
    fraud_avoided = cnp_spend * share_on_vcn * fraud_rate * fraud_cut
    reissues_avoided = reissue_rate * reissue_cost
    engagement = extra_spend * margin_on_spend
    return fraud_avoided + reissues_avoided + engagement


def cost_per_adopter(run_cost=1.20, call_rate=0.10, cost_per_call=8.00):
    return run_cost + call_rate * cost_per_call


def annual_net_benefit(adopters, fixed_cost=2_000_000, **assumptions):
    per_head = benefit_per_adopter(**assumptions) - cost_per_adopter()
    return adopters * per_head - fixed_cost


def breakeven_adoption(fixed_cost=2_000_000, **assumptions):
    per_head = benefit_per_adopter(**assumptions) - cost_per_adopter()
    if per_head <= 0:
        return None                       # never breaks even
    return fixed_cost / per_head / ELIGIBLE_CUSTOMERS


# ------------------------------------------------- performance: naive vs indexed
def authorize_naive(txn, card_list, history):
    """Same rules, but finds the card and its usage by SCANNING lists."""
    card = next((c for c in card_list if c["number"] == txn["card"]), None)   # O(C)
    if card is None:
        return "UNKNOWN_CARD"
    mine = [h for h in history if h["card"] == txn["card"]]                    # O(T)
    spent = sum(to_cents(h["amount"]) for h in mine)
    if card["limit"] is not None and spent + to_cents(txn["amount"]) > to_cents(card["limit"]):
        return "OVER_LIMIT"
    history.append(txn)
    return "APPROVE"


def authorize_indexed(txn, cards):
    card = cards.get(txn["card"])                                              # O(1)
    if card is None:
        return "UNKNOWN_CARD"
    amount = to_cents(txn["amount"])
    if card["limit"] is not None and card["spent_cents"] + amount > to_cents(card["limit"]):
        return "OVER_LIMIT"
    card["spent_cents"] += amount
    return "APPROVE"


def benchmark(sizes=(2_000, 4_000, 8_000, 16_000), n_cards=2_000, seed=7):
    rng = random.Random(seed)
    numbers = [with_check_digit("900123" + "3" + f"{i:08d}") for i in range(n_cards)]
    rows = []
    for n in sizes:
        txns = [{"card": rng.choice(numbers), "amount": round(rng.uniform(1, 80), 2)}
                for _ in range(n)]
        card_list = [{"number": x, "limit": 5_000.0} for x in numbers]
        t0 = time.perf_counter()
        history = []
        for t in txns:
            authorize_naive(t, card_list, history)
        naive = time.perf_counter() - t0
        cards = {x: {"limit": 5_000.0, "spent_cents": 0} for x in numbers}
        t0 = time.perf_counter()
        for t in txns:
            authorize_indexed(t, cards)
        fast = time.perf_counter() - t0
        rows.append((n, naive, fast))
    return rows


def main():
    print("=== Card numbers used in the case ===")
    for name in ("C1", "C2", "C3", "C4", "C5", "C6", "C7"):
        num = globals()[name]
        print(f"{name}: {num}  type digit={num[6]}  luhn_ok={luhn_ok(num)}")

    print("\n=== Luhn by hand: C1 ===")
    steps = luhn_steps(C1)
    print("digit (right to left):", " ".join(str(d) for _, d, _, _ in steps))
    print("double every 2nd     :", " ".join("x2" if dbl else " ." for _, _, dbl, _ in steps))
    print("value used           :", " ".join(str(v) for _, _, _, v in steps))
    total = sum(v for *_, v in steps)
    print(f"sum = {total} -> {'valid' if total % 10 == 0 else 'INVALID'} (must end in 0)")
    total4 = sum(v for *_, v in luhn_steps(C4))
    print(f"C4 (one digit mistyped): sum = {total4} -> {'valid' if total4 % 10 == 0 else 'INVALID'}")

    print("\n=== Debug replay ===")
    run(authorize_v1, "Code as given")
    run(_authorize_v1_b1_fixed, "After fixing the type-digit index only")
    run(authorize, "Fixed code (all bugs)")
    print("\nFloat trap: 55.50 + 42.02 + 2.48 =", 55.50 + 42.02 + 2.48)
    print("In cents   :", to_cents(55.50) + to_cents(42.02) + to_cents(2.48))

    print("\n=== Extension: 15-digit partner cards ===")
    c15 = with_check_digit("90012" + "2" + "75318642")
    print(f"15-digit card {c15}: luhn_ok {luhn_ok(c15)}, luhn_ok_v1 {luhn_ok_v1(c15)},"
          f" type digit {card_type_of(c15)}")
    cards = load_cards()
    cards[c15] = {"status": "active", "expiry": "06/28", "limit": 250.00}
    t15 = {"id": "T15", "card": c15, "merchant": "TicketPro", "amount": 64.00,
           "date": "2026-12-15"}
    print("authorize_v3 on T15 ->", authorize_v3(t15, cards))
    print("authorize_v3 on T14 (16-digit) ->",
          authorize_v3(TRANSACTIONS[-1], load_cards()))

    print("\n=== Stretch: velocity rule (max 3 approvals per rolling 24h) ===")
    guard = VelocityGuard()
    start = datetime(2026, 12, 1, 9, 0)
    for hours in (0, 2, 5, 9, 26):
        ts = start + timedelta(hours=hours)
        ok = guard.allows(C7, ts)
        if ok:
            guard.record(C7, ts)
        print(f"{ts:%b %d %H:%M}  ->  {'APPROVE' if ok else 'VELOCITY_LIMIT'}")

    print("\n=== Business value of virtual cards (illustrative numbers) ===")
    b, c = benefit_per_adopter(), cost_per_adopter()
    print(f"benefit/adopter ${b:.2f}  cost/adopter ${c:.2f}  net ${b - c:.2f}")
    be = breakeven_adoption()
    print(f"break-even adoption: {be:.2%} of {ELIGIBLE_CUSTOMERS:,} "
          f"({be * ELIGIBLE_CUSTOMERS:,.0f} adopters)")
    net15 = annual_net_benefit(0.15 * ELIGIBLE_CUSTOMERS)
    print(f"at 15% adoption: net ${net15:,.0f}/yr; payback on $3M build = "
          f"{3_000_000 / net15:.2f} years")
    be0 = breakeven_adoption(extra_spend=0)
    print(f"if engagement benefit is zero: break-even adoption = {be0:.1%}")

    print("\n=== Performance: scanning lists vs. dictionary lookups ===")
    for n, naive, fast in benchmark():
        print(f"n={n:>6,} txns   naive {naive:7.3f}s   indexed {fast:7.4f}s"
              f"   ~{naive / fast:,.0f}x faster")


# ---------------------------------------------------------------- self-check
def _run_checks(title, checks):
    print(f"{title} self-check")
    passed = 0
    for name, fn in checks:
        try:
            ok = bool(fn())
            print(f"  {'PASS' if ok else 'FAIL'}  {name}")
            passed += ok
        except NotImplementedError:
            print(f"  TODO  {name}")
        except Exception as exc:                      # show the error, keep going
            print(f"  ERROR {name}: {exc!r}")
    print(f"  {passed}/{len(checks)} checks passed")

def self_check():
    import math
    def all_expected():
        cards = load_cards()
        return all(authorize(t, cards) == EXPECTED[t["id"]] for t in TRANSACTIONS)
    def fifteen_digit():
        c15 = with_check_digit("90012" + "2" + "75318642")
        cards = load_cards()
        cards[c15] = {"status": "active", "expiry": "06/28", "limit": 250.00}
        t = {"card": c15, "merchant": "TicketPro", "amount": 64.00, "date": "2026-12-15"}
        return authorize_v3(t, cards) == "APPROVE"
    def velocity():
        g, start, out = VelocityGuard(), datetime(2026, 12, 1, 9, 0), []
        for h in (0, 2, 5, 9, 26):
            ts = start + timedelta(hours=h)
            ok = g.allows(C7, ts)
            if ok:
                g.record(C7, ts)
            out.append(ok)
        return out == [True, True, True, False, True]
    _run_checks("Case 2", [
        ("Luhn on 16 digits", lambda: luhn_ok(C1) and not luhn_ok(C4)),
        ("Luhn on an odd length (79927398713)", lambda: luhn_ok("79927398713")),
        ("expiry parsing", lambda: parse_expiry("03/27") == (2027, 3)),
        ("money in cents", lambda: to_cents(55.50) + to_cents(42.02) + to_cents(2.48) == 10_000),
        ("all 14 transactions match the hand trace", all_expected),
        ("15-digit partner card approved", fifteen_digit),
        ("velocity rule", velocity),
        ("break-even adoption = 6.06%", lambda: math.isclose(round(breakeven_adoption(), 4), 0.0606)),
    ])


if __name__ == "__main__":
    import sys
    self_check() if "--check" in sys.argv else main()

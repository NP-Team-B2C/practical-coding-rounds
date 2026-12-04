"""
Case 5 - Customer-service chatbot: dry-run the routing code, fix it, extend it,
and decide whether expanding the bot is worth it.
--------------------------------------------------------------------------------
Illustrative rules and numbers for practice. Standard library only.
"""
from itertools import combinations

SENSITIVE = {"fraud_report", "dispute_charge", "hardship", "bereavement", "complaint"}
AUTH_REQUIRED = {"check_balance", "make_payment", "lock_card", "replace_card"}
BOT_SUPPORTED = {"check_balance", "make_payment", "lock_card", "replace_card",
                 "payment_due_date", "branch_hours", "rewards_balance"}
CONFIDENCE_THRESHOLD = 0.75     # the bot acts only when it is at least this sure
MAX_BOT_ATTEMPTS = 2            # clarifying questions before we hand over

MESSAGES = [  # intent/confidence come from the language model upstream
    {"id": "M1", "text": "what's my balance",        "intent": "check_balance",
     "confidence": 0.92, "authenticated": False, "bot_attempts": 0},
    {"id": "M2", "text": "someone used my card in Ohio", "intent": "fraud_report",
     "confidence": 0.62, "authenticated": True,  "bot_attempts": 0},
    {"id": "M3", "text": "pay my bill",              "intent": "make_payment",
     "confidence": 0.75, "authenticated": True,  "bot_attempts": 0},
    {"id": "M4", "text": "uh the thing with my card", "intent": "unknown",
     "confidence": 0.40, "authenticated": True,  "bot_attempts": 2},
    {"id": "M5", "text": "I want to dispute a charge", "intent": "dispute_charge",
     "confidence": 0.95, "authenticated": True,  "bot_attempts": 0},
    {"id": "M6", "text": "what time do branches close", "intent": "branch_hours",
     "confidence": 0.88, "authenticated": False, "bot_attempts": 0},
    {"id": "M7", "text": "lock my card now",         "intent": "lock_card",
     "confidence": 0.97, "authenticated": True,  "bot_attempts": 0},
]
EXPECTED = {"M1": "AUTHENTICATE", "M2": "HUMAN_SPECIALIST", "M3": "BOT", "M4": "HUMAN",
            "M5": "HUMAN_SPECIALIST", "M6": "BOT", "M7": "BOT"}


def route_v1(msg):
    if msg["confidence"] <= CONFIDENCE_THRESHOLD:
        if msg["bot_attempts"] > MAX_BOT_ATTEMPTS:
            return "HUMAN"
        return "CLARIFY"
    if msg["intent"] in SENSITIVE:
        return "HUMAN_SPECIALIST"
    if msg["intent"] in AUTH_REQUIRED and msg["authenticated"]:
        return "AUTHENTICATE"
    if msg["intent"] in BOT_SUPPORTED:
        return "BOT"
    return "HUMAN"


def route(msg):
    """Rules are checked in priority order: safety first, then certainty,
    then capability, then security."""
    if msg["intent"] in SENSITIVE:                     # 1. never let the bot handle
        return "HUMAN_SPECIALIST"
    if msg["confidence"] < CONFIDENCE_THRESHOLD:       # 2. not sure enough
        if msg["bot_attempts"] >= MAX_BOT_ATTEMPTS:
            return "HUMAN"
        return "CLARIFY"
    if msg["intent"] not in BOT_SUPPORTED:             # 3. bot can't do it
        return "HUMAN"
    if msg["intent"] in AUTH_REQUIRED and not msg["authenticated"]:   # 4. security
        return "AUTHENTICATE"
    return "BOT"


HUMAN_WORDS = ("agent", "representative", "human", "person")
OPEN_HOUR, CLOSE_HOUR = 8, 22            # human queues staffed 08:00-22:00
ALWAYS_STAFFED = {"fraud_report"}        # the fraud line never closes


def route_v3(msg, hour):
    """New requirements: (1) customers can always ask for a person;
    (2) outside staffed hours, human hand-offs become callback tickets,
    except fraud, which is staffed 24/7."""
    words = msg["text"].lower().split()
    if any(w.strip(".,!?") in HUMAN_WORDS for w in words):
        decision = "HUMAN"
    else:
        decision = route(msg)
    staffed = OPEN_HOUR <= hour < CLOSE_HOUR
    if decision in ("HUMAN", "HUMAN_SPECIALIST") and not staffed:
        if msg["intent"] not in ALWAYS_STAFFED:
            return "CALLBACK_TICKET"
    return decision


# ------------------------------------------------- business case
COST_HUMAN = 8 * 1.00      # 8 min average handle time x $1.00 per agent-minute
COST_BOT = 0.50            # per bot-handled contact
FAIL_PENALTY = 1.5 * 1.00  # failed bot attempt adds 1.5 agent-minutes later
CHURN_COST = 0.001 * 150   # 0.1% extra attrition x $150 annual profit


def net_value_per_contact(containment):
    """Expected $ saved per contact moved into the bot's scope."""
    saved = containment * (COST_HUMAN - COST_BOT - CHURN_COST)
    lost = (1 - containment) * (COST_BOT + FAIL_PENALTY)
    return saved - lost


def monthly_net(contacts, containment, run_cost=40_000):
    return contacts * net_value_per_contact(containment) - run_cost


def breakeven_containment(contacts, monthly_target, run_cost=40_000, step=0.0001):
    """Lowest containment rate whose monthly net value reaches the target."""
    c = 0.0
    while c <= 1.0:
        if monthly_net(contacts, c, run_cost) >= monthly_target:
            return c
        c += step
    return None


def agents_needed(human_minutes, minutes_per_agent=160 * 60 * 0.75):
    """Agents = workload / productive minutes per agent per month (75% occupancy)."""
    return human_minutes / minutes_per_agent


# Candidate intents: (monthly contacts, expected containment, build sprints)
CANDIDATES = {
    "update_address":        (60_000, 0.75, 2),
    "rewards_redeem":        (45_000, 0.80, 1),
    "payment_plan_info":     (50_000, 0.55, 3),
    "card_activation":       (40_000, 0.85, 1),
    "travel_notice":         (25_000, 0.90, 1),
    "credit_limit_increase": (70_000, 0.45, 5),
    "statement_copy":        (30_000, 0.70, 2),
    "autopay_setup":         (35_000, 0.65, 3),
}
SPRINT_CAPACITY = 8


def intent_value(name):
    volume, containment, _ = CANDIDATES[name]
    return volume * net_value_per_contact(containment)


def greedy_pick(capacity=SPRINT_CAPACITY):
    """Best value per sprint first - fast, but not always optimal."""
    order = sorted(CANDIDATES, key=lambda n: intent_value(n) / CANDIDATES[n][2],
                   reverse=True)
    chosen, used = [], 0
    for name in order:
        if used + CANDIDATES[name][2] <= capacity:
            chosen.append(name)
            used += CANDIDATES[name][2]
    return chosen


def best_pick(capacity=SPRINT_CAPACITY):
    """Exhaustive search: 2^8 = 256 subsets, trivial here (0/1 knapsack)."""
    best, best_value = [], 0.0
    names = list(CANDIDATES)
    for k in range(len(names) + 1):
        for combo in combinations(names, k):
            if sum(CANDIDATES[n][2] for n in combo) <= capacity:
                value = sum(intent_value(n) for n in combo)
                if value > best_value:
                    best, best_value = list(combo), value
    return best


def main():
    print("=== Dry run: code as given vs. expected ===")
    print(f"  {'id':<4}{'message':<30}{'code as given':<18}{'expected'}")
    for m in MESSAGES:
        got, want = route_v1(m), EXPECTED[m["id"]]
        flag = "" if got == want else "  <-- wrong"
        print(f"  {m['id']:<4}{m['text']:<30}{got:<18}{want}{flag}")
    print("\n=== Fixed code ===")
    ok = sum(route(m) == EXPECTED[m["id"]] for m in MESSAGES)
    print(f"  {ok}/{len(MESSAGES)} match expected")

    print("\n=== New requirements ===")
    tests = [("please get me a human", "check_balance", 0.90, 14),
             ("I want to dispute a charge", "dispute_charge", 0.95, 23),
             ("someone used my card", "fraud_report", 0.91, 2),
             ("what's my balance", "check_balance", 0.93, 2)]
    for text, intent, conf, hour in tests:
        msg = {"text": text, "intent": intent, "confidence": conf,
               "authenticated": True, "bot_attempts": 0}
        print(f"  {hour:02d}:00  {text:<28} -> {route_v3(msg, hour)}")

    print("\n=== Business case: expand the bot to new intents ===")
    contacts = 168_000          # human contacts per month in the new intents
    containment = 0.60
    per = net_value_per_contact(containment)
    net = monthly_net(contacts, containment)
    print(f"  value per contact in scope: ${per:.2f}")
    print(f"  monthly net value: ${net:,.0f}  -> payback on $2.5M build: "
          f"{2_500_000 / net:.1f} months")
    print(f"  break-even containment (cover run cost): "
          f"{breakeven_containment(contacts, 0):.1%}")
    print(f"  break-even containment (12-month payback): "
          f"{breakeven_containment(contacts, 2_500_000 / 12):.1%}")

    human_contacts = 840_000
    before = human_contacts * 8
    contained = contacts * containment
    after = (human_contacts - contained) * 8 + (contacts - contained) * 1.5
    print(f"  agents needed: {agents_needed(before):,.0f} -> {agents_needed(after):,.0f}")

    print("\n=== Which intents to build first (8 sprints)? ===")
    for label, pick in (("greedy (value per sprint)", greedy_pick()),
                        ("exhaustive search", best_pick())):
        value = sum(intent_value(n) for n in pick)
        sprints = sum(CANDIDATES[n][2] for n in pick)
        print(f"  {label:<26} ${value:,.0f}/month using {sprints} sprints:")
        print(f"  {'':<26} {', '.join(pick)}")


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
    def v3():
        m = lambda text, intent: {"text": text, "intent": intent, "confidence": 0.9,
                                  "authenticated": True, "bot_attempts": 0}
        return (route_v3(m("get me a human", "check_balance"), 14) == "HUMAN"
                and route_v3(m("dispute this", "dispute_charge"), 23) == "CALLBACK_TICKET"
                and route_v3(m("fraud on my card", "fraud_report"), 2) == "HUMAN_SPECIALIST"
                and route_v3(m("balance please", "check_balance"), 2) == "BOT")
    _run_checks("Case 5", [
        ("fixed routing matches all 7 expected outcomes",
         lambda: all(route(m) == EXPECTED[m["id"]] for m in MESSAGES)),
        ("new requirements (agent request, after hours)", v3),
        ("value per contact at 60% containment = $3.61",
         lambda: math.isclose(round(net_value_per_contact(0.60), 2), 3.61)),
        ("break-even containment about 23.9%",
         lambda: round(breakeven_containment(168_000, 0), 3) == 0.239),
        ("agents needed today about 933", lambda: round(agents_needed(840_000 * 8)) == 933),
        ("exhaustive pick beats greedy", lambda: sum(map(intent_value, best_pick()))
         > sum(map(intent_value, greedy_pick()))),
    ])


if __name__ == "__main__":
    import sys
    self_check() if "--check" in sys.argv else main()

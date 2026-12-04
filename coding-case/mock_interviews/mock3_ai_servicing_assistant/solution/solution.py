"""Reference answers for Mock 3. Run from the mock's folder: python solution/solution.py"""
import copy
import csv
import os

PRICE_PER_M = {"large": {"input": 3.00, "output": 15.00}, "small": {"input": 0.25, "output": 1.25}}
PLATFORM_OVERHEAD = 0.004
HUMAN_COST = 6.00
BUILD_COST = 18_000_000         # Stage 3 reveal: platform, guardrails, model validation
RUN_TEAM_MONTHLY = 900_000      # Stage 3 reveal: team, monitoring, evaluation
REPEAT_RATE = 0.15               # Stage 4 reveal: 15% of "contained" chats come back to a human within 7 days
AVOIDABLE_SHARE = 0.60           # Stage 4 reveal: only 60% of human cost is avoidable in year one (fixed staffing)
SIMPLE_INTENTS = {"balance_inquiry", "payment_due_date", "card_lock_unlock"}
SMALL_MODEL_CONTAINMENT_DROP = 0.02   # Stage 5 reveal: small model resolves 2 points fewer
CACHED_PREFIX_SHARE = 0.70            # Stage 5 reveal: 70% of input tokens are a static prefix
CACHE_READ_PRICE_FACTOR = 0.10        # cached input billed at 10% of the input price

HERE = os.path.dirname(__file__)


def load():
    rows = list(csv.DictReader(open(os.path.join(HERE, "..", "data", "intents.csv"))))
    return [{k: (v if k == "intent" else float(v)) for k, v in r.items()} for r in rows]


def bot_cost(r, model="large", cache=False):
    p = PRICE_PER_M[model]
    tin = r["avg_turns"] * r["input_tokens_per_turn"]
    tout = r["avg_turns"] * r["output_tokens_per_turn"]
    in_price = p["input"]
    if cache:
        in_price = p["input"] * (1 - CACHED_PREFIX_SHARE) + p["input"] * CACHED_PREFIX_SHARE * CACHE_READ_PRICE_FACTOR
    return tin / 1e6 * in_price + tout / 1e6 * p["output"] + PLATFORM_OVERHEAD


def scenario(rows, route_small=False, cache=False, label="", repeat=0.0, avoidable=1.0):
    total_contacts = sum(r["monthly_contacts"] for r in rows)
    bot = human = contained_total = 0.0
    for r in rows:
        model = "small" if route_small and r["intent"] in SIMPLE_INTENTS else "large"
        cont = r["containment_rate"] - (SMALL_MODEL_CONTAINMENT_DROP if model == "small" else 0)
        cont *= (1 - repeat)                           # true resolution, not just "did not escalate"
        n = r["monthly_contacts"]
        bot += n * bot_cost(r, model, cache)          # every conversation starts with the bot
        human += n * (1 - cont) * HUMAN_COST           # escalations and repeats still cost a human
        contained_total += n * cont
    before = total_contacts * HUMAN_COST
    avoided = (before - human) * avoidable             # human cost actually released
    after = bot + RUN_TEAM_MONTHLY
    saving = avoided - after
    print(f"{label:38s} containment={contained_total/total_contacts:6.2%} bot=${bot:>10,.0f} human=${human:>12,.0f} "
          f"saving/mo=${saving:>12,.0f} payback={BUILD_COST/saving:5.2f} mo")
    return saving


def per_intent(rows):
    print("Per-intent unit cost (large model):")
    for r in rows:
        c = bot_cost(r)
        blended = c + (1 - r["containment_rate"]) * HUMAN_COST
        print(f"  {r['intent']:22s} bot=${c:.4f}/conv  blended=${blended:.3f}/contact  "
              f"saving vs human=${HUMAN_COST - blended:.3f}  break-even containment={c / HUMAN_COST:.2%}")


if __name__ == "__main__":
    rows = load()
    simple_mean = sum(r["containment_rate"] for r in rows) / len(rows)
    print(f"Simple mean of containment rates (the draft's number): {simple_mean:.2%}")
    per_intent(rows)
    print()
    scenario(rows, label="Stage 3: large model, as drafted")
    scenario(rows, label="Stage 4a: + repeats and fixed staffing", repeat=REPEAT_RATE, avoidable=AVOIDABLE_SHARE)
    reg = copy.deepcopy(rows)
    for r in reg:
        if r["intent"] == "dispute_charge":   # Stage 4b: disputes must go to a human after intake
            r["containment_rate"], r["avg_turns"] = 0.0, 2
    kw = dict(repeat=REPEAT_RATE, avoidable=AVOIDABLE_SHARE)
    base = scenario(reg, label="Stage 4b: + disputes to humans", **kw)
    small = scenario(reg, route_small=True, label="Stage 5a: + small model, simple intents", **kw)
    cache = scenario(reg, cache=True, label="Stage 5b: large model + prompt caching", **kw)
    print(f"\nSmall-model routing changes monthly saving by ${small - base:,.0f}; caching by ${cache - base:,.0f}.")
    one_point = sum(r["monthly_contacts"] for r in reg) * 0.01 * (1 - REPEAT_RATE) * HUMAN_COST * AVOIDABLE_SHARE
    print(f"One point of containment across all intents is worth about ${one_point:,.0f} a month.")

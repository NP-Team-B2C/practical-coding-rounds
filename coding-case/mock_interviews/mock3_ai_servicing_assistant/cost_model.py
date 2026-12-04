"""Unit economics for the AI servicing assistant pilot (draft from the product team).

Prices are illustrative list prices per MILLION tokens.
"""
import csv

PRICE_PER_M = {"large": {"input": 3.00, "output": 15.00}, "small": {"input": 0.25, "output": 1.25}}
PLATFORM_OVERHEAD = 0.004      # $ per conversation: orchestration, guardrails, logging
HUMAN_COST = 6.00              # $ fully loaded per human-handled contact


def load(path):
    return [{k: (v if k == "intent" else float(v)) for k, v in r.items()} for r in csv.DictReader(open(path))]


def bot_cost_per_conversation(r, model="large"):
    p = PRICE_PER_M[model]
    tokens_in = r["avg_turns"] * r["input_tokens_per_turn"]
    tokens_out = r["avg_turns"] * r["output_tokens_per_turn"]
    return tokens_in / 1000 * p["input"] + tokens_out / 1000 * p["output"] + PLATFORM_OVERHEAD


def monthly_costs(rows, model="large"):
    bot = human = 0.0
    for r in rows:
        contained = r["monthly_contacts"] * r["containment_rate"]
        escalated = r["monthly_contacts"] - contained
        bot += contained * bot_cost_per_conversation(r, model)
        human += escalated * (1 - r["containment_rate"]) * HUMAN_COST
    return bot, human


def weighted_containment(rows):
    return sum(r["containment_rate"] for r in rows) / len(rows)


if __name__ == "__main__":
    rows = load("data/intents.csv")
    bot, human = monthly_costs(rows)
    before = sum(r["monthly_contacts"] for r in rows) * HUMAN_COST
    print(f"containment={weighted_containment(rows):.1%} bot=${bot:,.0f} human=${human:,.0f} "
          f"total=${bot + human:,.0f} vs all-human=${before:,.0f}")

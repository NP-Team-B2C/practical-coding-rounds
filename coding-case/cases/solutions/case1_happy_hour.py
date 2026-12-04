"""
Case 1 - Juniper Coffee: the half-price afternoon happy hour
------------------------------------------------------------
An original practice case. The cafe, menu, prices, costs and volumes are invented.
Standard library only, so it runs in any interview editor.
"""

# One row per drink. "mix" = share of afternoon drinks sold today (2-5 pm, weekdays).
MENU = [
    {"drink": "drip coffee", "price": 3.00, "ingredients": 0.50, "mix": 0.20},
    {"drink": "cold brew",   "price": 4.50, "ingredients": 0.75, "mix": 0.20},
    {"drink": "latte",       "price": 5.75, "ingredients": 1.50, "mix": 0.40},
    {"drink": "mocha",       "price": 6.00, "ingredients": 2.00, "mix": 0.20},
]
CUP_COST = 0.25              # cup, lid and sleeve: the same for every drink

AFTERNOON_VOLUME = 300       # drinks per week, 2-5 pm on weekdays (revealed when asked)
DISCOUNT = 0.50              # "half price"


def weighted_average(values, weights):
    """sum(value * weight) / sum(weights). Works even if weights don't sum to 1."""
    if len(values) != len(weights):
        raise ValueError("values and weights must have the same length")
    total_weight = sum(weights)
    if total_weight <= 0:
        raise ValueError("weights must add up to a positive number")
    return sum(v * w for v, w in zip(values, weights)) / total_weight


def unit_cost(item, cup_cost):
    """Variable cost of one drink = ingredients + cup."""
    return item["ingredients"] + cup_cost


def drink_price(item, discount=0.0):
    """Price the customer pays. discount is a fraction: 0.5 means half price."""
    if not 0.0 <= discount <= 1.0:
        raise ValueError("discount must be between 0 and 1")
    return item["price"] * (1 - discount)


def unit_economics(menu, cup_cost, discount=0.0):
    """Average price, cost and profit per drink, weighted by the sales mix."""
    weights = [item["mix"] for item in menu]
    prices = [drink_price(item, discount) for item in menu]
    costs = [unit_cost(item, cup_cost) for item in menu]
    avg_price = weighted_average(prices, weights)
    avg_cost = weighted_average(costs, weights)
    return {"avg_price": avg_price, "avg_cost": avg_cost,
            "avg_profit": avg_price - avg_cost}


def breakeven_multiplier(profit_per_unit_now, profit_per_unit_new):
    """How many times today's volume keeps total profit unchanged."""
    if profit_per_unit_new <= 0:
        return float("inf")   # we lose money on every unit: no volume can fix it
    return profit_per_unit_now / profit_per_unit_new


MORNING_VOLUME = 2_000       # full-price drinks per week before 11 am (revealed in Twist 1)


def required_new_drinks(menu, cup_cost, afternoon, morning, shift_rate=0.0,
                        discount=DISCOUNT, extra_profit_per_new=0.0):
    """Happy hour in the afternoon only.
    shift_rate: share of morning drinks that move to the afternoon to get the discount.
    extra_profit_per_new: profit on anything else a NEW customer buys (Twist 2).
    Returns (new afternoon drinks needed, afternoon total at break-even)."""
    full = unit_economics(menu, cup_cost)["avg_profit"]
    promo = unit_economics(menu, cup_cost, discount)["avg_profit"]
    target = (morning + afternoon) * full                    # profit to protect
    moved = morning * shift_rate
    profit_now = (morning - moved) * full + (afternoon + moved) * promo
    per_new = promo + extra_profit_per_new
    if per_new <= 0:
        return float("inf"), float("inf")
    needed = max(0.0, (target - profit_now) / per_new)
    return needed, afternoon + moved + needed


PASTRY_ATTACH = 0.25         # share of NEW happy-hour customers who add a pastry
PASTRY_PROFIT = 2.00         # $ profit per pastry ($3.50 price - $1.50 cost)


DRINKS_PER_BARISTA = 600     # drinks/week one barista can make 2-5 pm (40/hour x 15 hours)
BARISTAS_TODAY = 1
EXTRA_BARISTA_COST = 360     # $/week for one more barista on that shift ($24/hour x 15 hours)


def labour_cost_for(volume):
    """Extra weekly labour needed above today's capacity (a step cost)."""
    capacity = DRINKS_PER_BARISTA * BARISTAS_TODAY
    if volume <= capacity:
        return 0.0
    extra_baristas = -(-(volume - capacity) // DRINKS_PER_BARISTA)   # ceiling division
    return extra_baristas * EXTRA_BARISTA_COST


def net_weekly_profit(volume, profit_per_drink):
    # round to cents: 1.00 can be stored as 0.9999999..., so tidy the float noise
    return round(volume * profit_per_drink - labour_cost_for(volume), 2) + 0.0


def breakeven_with_capacity(profit_per_drink, target, max_volume=5_000):
    """Smallest weekly volume whose net profit reaches the target, else None."""
    for volume in range(0, max_volume + 1):
        if net_weekly_profit(volume, profit_per_drink) >= target:
            return volume
    return None


def avg_profit_per_drink_BUGGY(menu, cup_cost, discount=0.0):
    total_profit = 0
    for item in menu:
        price = item["price"] * discount if discount else item["price"]
        cost = item["ingredients"]
        total_profit += price - cost
    return total_profit / len(menu)


def avg_profit_per_drink(menu, cup_cost, discount=0.0):
    weights = [item["mix"] for item in menu]
    if abs(sum(weights) - 1.0) > 0.001:                       # data-quality guard
        print(f"WARNING: mix adds up to {sum(weights):.3f}, not 1.0")
    if not 0.0 <= discount <= 1.0:                             # guard against 50 vs 0.5
        raise ValueError("discount must be between 0 and 1")
    margins = []
    for item in menu:
        price = item["price"] * (1 - discount)                 # fix 1
        cost = item["ingredients"] + cup_cost                  # fix 2
        margins.append(price - cost)
    return weighted_average(margins, weights)                  # fix 3


def discount_sensitivity(menu, cup_cost, discounts, volume_today):
    """For each discount: profit per drink, the break-even multiplier, and the
    break-even volume once extra baristas are paid for."""
    now = unit_economics(menu, cup_cost)["avg_profit"]
    target = round(now * volume_today, 2)
    rows = []
    for d in discounts:
        new = unit_economics(menu, cup_cost, d)["avg_profit"]
        rows.append((d, new, breakeven_multiplier(now, new),
                     breakeven_with_capacity(new, target)))
    return rows


def main():
    print("=== Part 1: today vs. half price (mix unchanged) ===")
    today = unit_economics(MENU, CUP_COST)
    promo = unit_economics(MENU, CUP_COST, DISCOUNT)
    mult = breakeven_multiplier(today["avg_profit"], promo["avg_profit"])
    for name, r in (("Today", today), ("Half price", promo)):
        print(f"{name:10} price ${r['avg_price']:.2f}  cost ${r['avg_cost']:.2f}"
              f"  profit ${r['avg_profit']:.2f}")
    print(f"Break-even volume = {mult:.2f}x today "
          f"({mult * AFTERNOON_VOLUME:,.0f} afternoon drinks/week vs {AFTERNOON_VOLUME:,})")

    print("\n=== Twist 1: some morning customers wait for the discount ===")
    for rate in (0.0, 0.05):
        new, total = required_new_drinks(MENU, CUP_COST, AFTERNOON_VOLUME,
                                         MORNING_VOLUME, rate)
        print(f"shift {rate:.0%}: need {new:,.0f} new afternoon drinks/week"
              f" -> afternoon total {total:,.0f} ({total / AFTERNOON_VOLUME:.2f}x)")

    print("\n=== Twist 2: new customers also buy pastries ===")
    extra = PASTRY_ATTACH * PASTRY_PROFIT                    # $0.50 per new customer
    for rate in (0.0, 0.05):
        new, total = required_new_drinks(MENU, CUP_COST, AFTERNOON_VOLUME,
                                         MORNING_VOLUME, rate,
                                         extra_profit_per_new=extra)
        print(f"shift {rate:.0%}: need {new:,.0f} new afternoon drinks/week"
              f" -> afternoon total {total:,.0f} ({total / AFTERNOON_VOLUME:.2f}x)")

    print("\n=== Twist 3: barista capacity (step costs) ===")
    target = round(today["avg_profit"] * AFTERNOON_VOLUME, 2)          # $1,050/week
    for volume in (600, 1_050, 1_200, 1_800):
        net = net_weekly_profit(volume, promo["avg_profit"])
        print(f"half price, {volume:,}/week: margin ${volume * promo['avg_profit']:,.0f}"
              f" - labour ${labour_cost_for(volume):,.0f} = net ${net:,.0f}")
    be = breakeven_with_capacity(promo["avg_profit"], target)
    print(f"break-even incl. labour: {be:,} drinks/week ({be / AFTERNOON_VOLUME:.2f}x)")

    print("\n=== Bug hunt ===")
    print("discount   buggy    fixed")
    for d in (0.0, 0.2, 0.5, 1.0):
        print(f"  {d:>4.0%}   {avg_profit_per_drink_BUGGY(MENU, CUP_COST, d):6.3f}"
              f"   {avg_profit_per_drink(MENU, CUP_COST, d):6.3f}")

    print("\n=== Sensitivity: discount vs. break-even volume ===")
    for d, new, m, be in discount_sensitivity(MENU, CUP_COST,
                                              [0.10, 0.20, 0.25, 0.30, 0.40, 0.50],
                                              AFTERNOON_VOLUME):
        print(f"{d:>4.0%} off: profit/drink ${new:.2f}  break-even {m:.2f}x"
              f"  with labour {be:,} drinks ({be / AFTERNOON_VOLUME:.2f}x)")

    print("\n=== Counter-proposal: 20% off, with pastries ===")
    for rate in (0.0, 0.05):
        new, total = required_new_drinks(MENU, CUP_COST, AFTERNOON_VOLUME,
                                         MORNING_VOLUME, rate, discount=0.20,
                                         extra_profit_per_new=extra)
        print(f"shift {rate:.0%}: afternoon total {total:,.0f}/week"
              f" ({total / AFTERNOON_VOLUME:.2f}x), extra labour ${labour_cost_for(total):,.0f}")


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
    _run_checks("Case 1", [
        ("weighted average price = $5.00",
         lambda: math.isclose(weighted_average([3.00, 4.50, 5.75, 6.00],
                                               [0.2, 0.2, 0.4, 0.2]), 5.00)),
        ("half price of a $5.75 latte = $2.875",
         lambda: math.isclose(drink_price(MENU[2], 0.5), 2.875)),
        ("profit per drink today = $3.50",
         lambda: math.isclose(unit_economics(MENU, CUP_COST)["avg_profit"], 3.50)),
        ("profit per drink at half price = $1.00",
         lambda: math.isclose(unit_economics(MENU, CUP_COST, 0.5)["avg_profit"], 1.00)),
        ("break-even multiplier = 3.5x",
         lambda: math.isclose(breakeven_multiplier(3.50, 1.00), 3.5)),
        ("loss-making promo -> inf", lambda: breakeven_multiplier(3.50, -0.10) == float("inf")),
        ("no morning shift: +750 new drinks",
         lambda: round(required_new_drinks(MENU, CUP_COST, 300, 2_000, 0.0)[0]) == 750),
        ("5% morning shift: +1,000 new drinks",
         lambda: round(required_new_drinks(MENU, CUP_COST, 300, 2_000, 0.05)[0]) == 1_000),
        ("pastries ($0.50 per new customer): +500 new drinks",
         lambda: round(required_new_drinks(MENU, CUP_COST, 300, 2_000, 0.0,
                                           extra_profit_per_new=0.50)[0]) == 500),
        ("step labour cost", lambda: (labour_cost_for(600), labour_cost_for(1_200),
                                      labour_cost_for(1_201)) == (0, 360, 720)),
        ("break-even with labour at half price = 1,770",
         lambda: breakeven_with_capacity(1.00, 1_050) == 1_770),
        ("fixed bug-hunt function",
         lambda: math.isclose(avg_profit_per_drink(MENU, CUP_COST), 3.50)
         and math.isclose(avg_profit_per_drink(MENU, CUP_COST, 0.2), 2.50)),
    ])


if __name__ == "__main__":
    import sys
    self_check() if "--check" in sys.argv else main()

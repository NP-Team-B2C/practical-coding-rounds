"""
Case 4 - Shipping cost optimization: cost, performance and delivery time
-------------------------------------------------------------------------
Illustrative carriers and rates for practice. Standard library only.
"""
import csv
import io
import math
import random
import time
from bisect import bisect_left
from collections import Counter

# (max weight in lb, base price) per tier; zone surcharge; transit days by zone
CARRIERS = {
    "Swift": {"tiers": [(1, 6.50), (3, 8.00), (5, 9.75), (10, 13.50), (20, 19.00)],
              "zone_fee": {1: 0, 2: 0, 3: 1.00, 4: 1.00, 5: 2.00, 6: 2.00, 7: 3.50, 8: 3.50},
              "days": {1: 1, 2: 1, 3: 2, 4: 2, 5: 2, 6: 2, 7: 2, 8: 2}},
    "Value": {"tiers": [(1, 4.20), (3, 5.10), (5, 6.40), (10, 9.80), (20, 14.20)],
              "zone_fee": {1: 0, 2: 0, 3: 0.75, 4: 0.75, 5: 1.50, 6: 1.50, 7: 2.50, 8: 2.50},
              "days": {1: 3, 2: 3, 3: 4, 4: 4, 5: 5, 6: 5, 7: 6, 8: 6}},
    "Express": {"tiers": [(1, 11.00), (3, 13.50), (5, 16.00), (10, 22.00), (20, 31.00)],
                "zone_fee": {1: 0, 2: 0, 3: 1.50, 4: 1.50, 5: 3.00, 6: 3.00, 7: 4.50, 8: 4.50},
                "days": {z: 1 for z in range(1, 9)}},
}
PROMISE_DAYS = {"standard": 5, "two_day": 2, "next_day": 1}
CURRENT_POLICY = {"standard": "Swift", "two_day": "Swift", "next_day": "Express"}
LB_PER_KG = 2.20462

SAMPLE_CSV = """order_id,weight,unit,zone,service,order_value
O-101,2.4,lb,5,standard,64.00
O-102,0.8,lb,2,next_day,38.50
O-103,1.5,kg,3,two_day,120.00
O-104,6.0,lb,7,standard,89.99
O-105,3.0,lb,4,standard,45.00
O-106,,lb,6,standard,52.00
O-107,4.2,lb,,two_day,73.00
O-108,24.0,lb,5,standard,210.00
O-109,1.0,lb,1,standard,19.99
O-110,0,lb,3,standard,15.00
O-102,0.8,lb,2,next_day,38.50
O-111,9.5,lb,8,next_day,140.00
O-112,12.0,lb,2,two_day,95.00
"""


# ---------------------------------------------------------------- pricing
def quote(carrier, weight_lb, zone):
    """Price for one parcel, or None if the carrier has no rate (too heavy)."""
    card = CARRIERS[carrier]
    for max_lb, base in card["tiers"]:            # tiers are sorted by weight
        if weight_lb <= max_lb:
            return base + card["zone_fee"][zone]
    return None


def best_option(order):
    """Cheapest carrier that meets the delivery promise -> (carrier, cost)."""
    promise = PROMISE_DAYS[order["service"]]
    best = None
    for name, card in CARRIERS.items():
        if card["days"][order["zone"]] > promise:  # too slow: not allowed
            continue
        price = quote(name, order["weight_lb"], order["zone"])
        if price is not None and (best is None or price < best[1]):
            best = (name, price)
    return best




def current_option(order):
    name = CURRENT_POLICY[order["service"]]
    return name, quote(name, order["weight_lb"], order["zone"])


ON_TIME = {"Swift": 0.98, "Value": 0.92, "Express": 0.995}
LATE_COST = 4.00       # service credit + support contact per late order


def best_option_expected(order, late_cost=LATE_COST):
    """Like best_option, but compares EXPECTED cost = price + P(late) x late cost."""
    promise = PROMISE_DAYS[order["service"]]
    best = None
    for name, card in CARRIERS.items():
        if card["days"][order["zone"]] > promise:
            continue
        price = quote(name, order["weight_lb"], order["zone"])
        if price is None:
            continue
        expected = price + (1 - ON_TIME[name]) * late_cost
        if best is None or expected < best[1]:
            best = (name, expected)
    return best


# ---------------------------------------------------------------- data quality
def clean_orders(text, missing_zone_policy=8, max_weight=20):
    """Returns (clean orders, exceptions). Every decision is logged."""
    clean, exceptions, seen = [], [], set()
    for r in csv.DictReader(io.StringIO(text)):
        oid = r["order_id"]
        if oid in seen:
            exceptions.append((oid, "duplicate row dropped"))
            continue
        seen.add(oid)
        if r["weight"] in ("", None) or float(r["weight"]) <= 0:
            exceptions.append((oid, "missing/zero weight: hold for warehouse"))
            continue
        weight = float(r["weight"])
        if r["unit"].strip().lower() == "kg":
            weight *= LB_PER_KG                     # convert before pricing
        if weight > max_weight:
            exceptions.append((oid, f"{weight:.1f} lb oversize: send to freight"))
            continue
        if r["zone"] == "":
            zone = missing_zone_policy              # worst case, and flag it
            exceptions.append((oid, f"zone missing: priced as zone {zone}"))
        else:
            zone = int(r["zone"])
        clean.append({"order_id": oid, "weight_lb": weight, "zone": zone,
                      "service": r["service"], "value": float(r["order_value"])})
    return clean, exceptions


# ---------------------------------------------------------------- daily volume
def synthetic_orders(n=10_000, seed=11):
    """A day of clean orders with a realistic shape (for aggregate numbers)."""
    rng = random.Random(seed)
    services = ["standard"] * 70 + ["two_day"] * 22 + ["next_day"] * 8
    zones = [1, 2, 2, 3, 3, 4, 4, 4, 5, 5, 5, 6, 6, 7, 7, 8]
    orders = []
    for i in range(n):
        weight = min(19.9, max(0.2, rng.lognormvariate(0.6, 0.75)))
        value = round(max(8.0, rng.lognormvariate(3.75, 0.55)), 2)
        orders.append({"order_id": f"S{i:05d}", "weight_lb": round(weight, 1),
                       "zone": rng.choice(zones), "service": rng.choice(services),
                       "value": value})
    return orders


def cost_summary(orders, chooser):
    total, share = 0.0, Counter()
    for o in orders:
        carrier, cost = chooser(o)
        total += cost
        share[carrier] += 1
    return total, share


def plan_with_volume_discount(orders, discount=0.12, min_share=0.60,
                              carrier="Swift"):
    """Cheapest plan when `carrier` gives `discount` only if it carries at least
    `min_share` of orders. Returns (total cost, carrier share, assignments)."""
    def options(o):
        out = {}
        for name, card in CARRIERS.items():
            if card["days"][o["zone"]] <= PROMISE_DAYS[o["service"]]:
                p = quote(name, o["weight_lb"], o["zone"])
                if p is not None:
                    out[name] = p * (1 - discount) if name == carrier else p
        return out

    plan, penalties = {}, []
    for o in orders:
        opts = options(o)
        best = min(opts, key=opts.get)
        plan[o["order_id"]] = (best, opts[best])
        if best != carrier and carrier in opts:          # could move to Swift
            penalties.append((opts[carrier] - opts[best], o["order_id"], opts[carrier]))

    needed = math.ceil(min_share * len(orders))
    on_carrier = sum(1 for c, _ in plan.values() if c == carrier)
    penalties.sort()                                     # cheapest moves first
    for extra_cost, oid, price in penalties[:max(0, needed - on_carrier)]:
        plan[oid] = (carrier, price)
    total = sum(cost for _, cost in plan.values())
    share = sum(1 for c, _ in plan.values() if c == carrier) / len(orders)
    return total, share, plan


TIER_LIMITS = [1, 3, 5, 10, 20]          # same breakpoints for every carrier


def build_lookup():
    """Pre-compute the best carrier for every (tier, zone, service) combination:
    5 tiers x 8 zones x 3 services = 120 entries, computed once."""
    table = {}
    for t, max_lb in enumerate(TIER_LIMITS):
        for zone in range(1, 9):
            for service in PROMISE_DAYS:
                probe = {"weight_lb": max_lb, "zone": zone, "service": service}
                table[(t, zone, service)] = best_option(probe)
    return table


LOOKUP = {}                               # filled on first use


def best_option_fast(order):
    if not LOOKUP:
        LOOKUP.update(build_lookup())
    tier = bisect_left(TIER_LIMITS, order["weight_lb"])   # O(log tiers)
    return LOOKUP[(tier, order["zone"], order["service"])]


# ---------------------------------------------------------------- free shipping
def free_shipping_breakeven(orders, threshold=50.0, fee=5.99, margin=0.35,
                            top_up_rate=0.25, top_up_band=15.0, overshoot=3.0,
                            ship_cost=7.00):
    """New orders per day needed so 'free shipping over $threshold' pays off."""
    above = [o for o in orders if o["value"] >= threshold]
    near = [o for o in orders if threshold - top_up_band <= o["value"] < threshold]
    lost_fees = len(above) * fee
    # customers who top up: earn margin on the extra items, lose the fee
    top_ups = top_up_rate * len(near)
    avg_extra = (sum(threshold - o["value"] for o in near) / max(1, len(near))
                 + overshoot)
    top_up_net = top_ups * (margin * avg_extra - fee)
    # a brand-new order looks like today's orders above the threshold
    avg_new_value = sum(o["value"] for o in above) / max(1, len(above))
    per_new_order = margin * avg_new_value - ship_cost
    shortfall = lost_fees - top_up_net
    new_orders = shortfall / per_new_order
    return {"orders_above": len(above), "lost_fees": lost_fees,
            "top_up_net": top_up_net, "per_new_order": per_new_order,
            "new_orders_needed": new_orders, "lift": new_orders / len(orders)}


def main():
    print("=== Sample orders: clean + price ===")
    sample, exceptions = clean_orders(SAMPLE_CSV)
    for oid, why in exceptions:
        print(f"  EXCEPTION {oid}: {why}")
    print(f"  {'order':<7}{'lb':>6}{'zone':>5} {'service':<10}{'current':>16}{'best':>17}")
    for o in sample:
        cur, best = current_option(o), best_option(o)
        print(f"  {o['order_id']:<7}{o['weight_lb']:>6.2f}{o['zone']:>5} {o['service']:<10}"
              f"{cur[0]:>9} {cur[1]:>6.2f}{best[0]:>10} {best[1]:>6.2f}")

    print("\n=== One day of volume (10,000 synthetic orders) ===")
    day = synthetic_orders()
    cur_total, cur_share = cost_summary(day, current_option)
    opt_total, opt_share = cost_summary(day, best_option)
    mix = lambda share: "  ".join(f"{k} {v:,}" for k, v in share.most_common())
    print(f"  current : ${cur_total:,.0f}/day (${cur_total / len(day):.2f}/order)  {mix(cur_share)}")
    print(f"  optimal : ${opt_total:,.0f}/day (${opt_total / len(day):.2f}/order)  {mix(opt_share)}")
    print(f"  savings : ${cur_total - opt_total:,.0f}/day = "
          f"${(cur_total - opt_total) * 365 / 1e6:,.2f}M/yr "
          f"({1 - opt_total / cur_total:.1%})")

    print("\n=== New info: Swift offers 12% off if it keeps >= 60% of orders ===")
    total, share, _ = plan_with_volume_discount(day)
    print(f"  keep 60% on Swift : ${total:,.0f}/day (Swift share {share:.0%})")
    print(f"  ignore the offer  : ${opt_total:,.0f}/day (Swift share "
          f"{opt_share['Swift'] / len(day):.0%})")
    better = "take the discount" if total < opt_total else "ignore the discount"
    print(f"  -> {better}: difference ${abs(opt_total - total):,.0f}/day")

    print("\n=== Follow-up: include the expected cost of late deliveries ===")
    for late_cost in (4.00, 20.00, 40.00, 80.00):
        exp_total, exp_share = cost_summary(day, lambda o: best_option_expected(o, late_cost))
        print(f"  late cost ${late_cost:>5.2f}: expected ${exp_total:,.0f}/day  {mix(exp_share)}")
    print("  Value -> Swift flips only when 0.06 x late cost > the $2.30-$5.30 price gap:")
    print("  above ~$38 per late order, and for every order by ~$88")

    print("\n=== Performance: per-order search vs. pre-computed lookup ===")
    big = synthetic_orders(200_000, seed=3)
    t0 = time.perf_counter(); slow = [best_option(o) for o in big]; t1 = time.perf_counter()
    fast = [best_option_fast(o) for o in big]; t2 = time.perf_counter()
    same = sum(1 for a, b in zip(slow, fast) if a == b)
    print(f"  search {t1 - t0:.2f}s   lookup {t2 - t1:.2f}s   "
          f"same answer on {same:,}/{len(big):,} orders")

    print("\n=== Free shipping on orders >= $50 ===")
    r = free_shipping_breakeven(day, ship_cost=opt_total / len(day))
    print(f"  orders >= $50 today: {r['orders_above']:,} -> lost fees ${r['lost_fees']:,.0f}/day")
    print(f"  top-up orders net  : ${r['top_up_net']:,.0f}/day")
    print(f"  each new order adds: ${r['per_new_order']:.2f}")
    print(f"  break-even: {r['new_orders_needed']:,.0f} new orders/day (+{r['lift']:.1%})")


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
    o101 = {"weight_lb": 2.4, "zone": 5, "service": "standard"}
    o102 = {"weight_lb": 0.8, "zone": 2, "service": "next_day"}
    day = synthetic_orders()
    _run_checks("Case 4", [
        ("quote with zone surcharge", lambda: math.isclose(quote("Value", 2.4, 5), 6.60)),
        ("no rate above 20 lb", lambda: quote("Swift", 24, 5) is None),
        ("cheapest carrier that meets the promise",
         lambda: best_option(o101) == ("Value", 6.60) and best_option(o102) == ("Swift", 6.50)),
        ("cleaning: 9 clean orders + 5 exceptions",
         lambda: [len(x) for x in clean_orders(SAMPLE_CSV)] == [9, 5]),
        ("daily optimal cost about $86,421",
         lambda: round(cost_summary(day, best_option)[0]) == 86_421),
        ("lookup table gives the same answers",
         lambda: all(best_option(o) == best_option_fast(o) for o in day)),
        ("volume discount plan keeps 60% on Swift",
         lambda: math.isclose(plan_with_volume_discount(day)[1], 0.60)),
        ("free shipping break-even about 1,304 orders/day",
         lambda: round(free_shipping_breakeven(day, ship_cost=cost_summary(day, best_option)[0] / len(day))["new_orders_needed"]) == 1_304),
    ])


if __name__ == "__main__":
    import sys
    self_check() if "--check" in sys.argv else main()

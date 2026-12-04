"""
P1 - The average-of-averages trap (weighted averages and mix shifts)
Five branches report their loan-approval rates. Leadership wants ONE number.
"""
import math

BRANCHES = [
    {"branch": "North",   "applications": 1200, "approved": 780},
    {"branch": "South",   "applications": 300,  "approved": 240},
    {"branch": "East",    "applications": 2500, "approved": 1250},
    {"branch": "West",    "applications": 150,  "approved": 135},
    {"branch": "Central", "applications": 850,  "approved": 595},
]


def rate_buggy(branches):
    """Code currently used in the weekly report."""
    rates = [b["approved"] / b["applications"] for b in branches]
    return sum(rates) / len(rates)


def overall_rate(branches):
    """Task 1: the correct overall approval rate (ignore branches with 0 apps)."""
    apps = sum(b["applications"] for b in branches)
    approved = sum(b["approved"] for b in branches)
    return approved / apps if apps else 0.0


def with_volume_change(branches, branch, factor):
    """Task 2: return a NEW list where `branch` gets `factor` x applications
    and approvals (its rate stays the same). Do not modify the input."""
    out = []
    for b in branches:
        if b["branch"] == branch:
            b = {**b, "applications": b["applications"] * factor,
                 "approved": b["approved"] * factor}
        out.append(b)
    return out


def mix_vs_rate_effect(before, after):
    """Task 3 (stretch): split the change in overall rate into
    mix effect   = sum((share_after - share_before) * rate_before)
    rate effect  = sum(share_after * (rate_after - rate_before))
    Branches are matched by name. Returns (mix_effect, rate_effect)."""
    def shares_and_rates(rows):
        total = sum(r["applications"] for r in rows)
        return {r["branch"]: (r["applications"] / total,
                              r["approved"] / r["applications"]) for r in rows}
    b, a = shares_and_rates(before), shares_and_rates(after)
    mix = sum((a[k][0] - b[k][0]) * b[k][1] for k in b)
    rate = sum(a[k][0] * (a[k][1] - b[k][1]) for k in b)
    return mix, rate


def run_tests():
    assert math.isclose(rate_buggy(BRANCHES), 0.71)          # what the report shows
    assert math.isclose(overall_rate(BRANCHES), 0.60)         # 3,000 / 5,000
    nxt = with_volume_change(BRANCHES, "East", 2)
    assert BRANCHES[2]["applications"] == 2500                # input unchanged
    assert math.isclose(overall_rate(nxt), 4250 / 7500)       # 56.7%
    mix, rate = mix_vs_rate_effect(BRANCHES, nxt)
    assert math.isclose(mix + rate, overall_rate(nxt) - overall_rate(BRANCHES))
    assert math.isclose(rate, 0.0, abs_tol=1e-12)             # no branch got worse
    print("P1: all tests passed")
    print(f"  report says {rate_buggy(BRANCHES):.1%}, truth is {overall_rate(BRANCHES):.1%}")
    print(f"  East doubles volume -> overall {overall_rate(nxt):.1%}"
          f" (mix effect {mix:+.1%}, rate effect {rate:+.1%})")


if __name__ == "__main__":
    import sys
    import traceback
    try:
        run_tests()
    except NotImplementedError:
        print("Not finished yet: fill in the TODOs, then run again.")
    except AssertionError:
        frame = traceback.extract_tb(sys.exc_info()[2])[-1]
        print(f"A check failed on line {frame.lineno}: {frame.line}")

"""Review the sample size plan against its own decision rule.

Written after the results were known. The plan and its thresholds are unchanged.
"""

import argparse
import sys
from math import ceil, sqrt
from pathlib import Path
from statistics import NormalDist

from run import HERE, analyse

sys.path.insert(0, str(HERE.parent))
from plan import per_arm  # noqa: E402

Z = NormalDist()
DAILY = 2500  # eligible learners per day assumed in the plan, split equally between versions


def pass_probability(control, change, n_a, n_b, bound, tail, minimum=None):
    """Chance that the lower confidence bound clears `bound` and the estimate reaches `minimum`."""
    treatment = control + change
    se = sqrt(control * (1 - control) / n_a + treatment * (1 - treatment) / n_b)
    cut = bound + Z.inv_cdf(1 - tail) * se
    if minimum is not None:
        cut = max(cut, minimum)
    return 1 - Z.cdf((cut - change) / se)


def learners_needed(control, change, bound, tail, minimum=None, target=.8):
    """Smallest equal group size that passes the rule with the target probability."""
    low, high = 1, 2
    while pass_probability(control, change, high, high, bound, tail, minimum) < target:
        low, high = high, high * 2
    while high - low > 1:
        middle = (low + high) // 2
        if pass_probability(control, change, middle, middle, bound, tail, minimum) < target:
            low = middle
        else:
            high = middle
    return high


def weeks(per_version, share=1.0):
    return ceil(2 * per_version / (7 * DAILY * share))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=HERE.parent / "data" / "experiment")
    args = parser.parse_args()
    results, effects = analyse(args.data)

    planned = 4 * 7 * DAILY // 2
    completion = dict(bound=0, tail=.025, minimum=.0075)
    print(f"Completion rule at the planned {planned:,} learners per version and a 25% baseline")
    for gain in (0, .005, .0075, .01, .015):
        chance = pass_probability(.25, gain, planned, planned, **completion)
        print(f"  true gain {100 * gain:.2f} points: rule met in {chance:.1%} of tests")
    needed = learners_needed(.25, .01, **completion)
    print(f"  80% chance of meeting the rule at a true gain of 1 point: {needed:,} per version, "
          f"{weeks(needed)} weeks")
    smaller = per_arm(.25, .2575, .0075, .025)
    print(f"  80% power to detect a gain of 0.75 points: {smaller:,} per version, {weeks(smaller)} weeks")

    access = dict(bound=-.01, tail=.05)
    print("\nResource access: learners per version for 80% power when nothing changes")
    observed = effects["opened_resource"]["A"] / 100
    for label, baseline in (("planned", .12), ("observed in A", observed)):
        print(f"  {label} baseline {baseline:.2%}: {per_arm(baseline, baseline, .01, .05):,}")

    for label, device in (("All learners", None), ("Assigned on desktop", "desktop")):
        arms = {row["variant"]: row for row in results["outcomes"] if row["initial_device"] == device}
        n_a, n_b = arms["A"]["assigned"], arms["B"]["assigned"]
        rate = arms["A"]["opened_resource"] / n_a
        se = sqrt(2 * rate * (1 - rate) / ((n_a + n_b) / 2))
        print(f"\n{label}: {n_a:,} and {n_b:,} learners, {rate:.2%} opened a file in A")
        print(f"  largest observed decline that still passes: {100 * (-.01 + Z.inv_cdf(.95) * se):+.2f} points")
        for change in (0, -.005, -.01):
            chance = pass_probability(rate, change, n_a, n_b, **access)
            print(f"  true change {100 * change:+.2f} points: rule met in {chance:.1%} of tests")
        if device:
            share = (n_a + n_b) / sum(row["assigned"] for row in results["outcomes"] if row["initial_device"] is None)
            estimate = (arms["B"]["opened_resource"] / n_b) - rate
            print(f"  A desktop-only test, with {share:.1%} of learners assigned on desktop:")
            for change in (0, -.0025, -.005, estimate):
                needed = learners_needed(rate, change, **access)
                print(f"    true change {100 * change:+.2f} points: {needed:,} desktop learners per version, "
                      f"{weeks(needed, share)} weeks")

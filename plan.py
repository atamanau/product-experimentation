"""Approximate learners per arm and round enrolment up to complete weeks."""

from math import ceil, sqrt
from statistics import NormalDist


def per_arm(control, treatment, distance, alpha_tail, power=0.8):
    z = NormalDist().inv_cdf
    pooled = (control + treatment) / 2
    null_sd = sqrt(2 * pooled * (1 - pooled))
    alternative_sd = sqrt(control * (1 - control) + treatment * (1 - treatment))
    return ceil(((z(1 - alpha_tail) * null_sd + z(power) * alternative_sd) / distance) ** 2)


if __name__ == "__main__":
    completion = per_arm(0.25, 0.26, 0.01, 0.025)
    # Equal rates under the planning alternative; the harm boundary is one point below zero.
    access = per_arm(0.12, 0.12, 0.01, 0.05)
    weeks = ceil(2 * max(completion, access) / (7 * 2500))
    print(f"Completion: {completion:,} learners per arm")
    print(f"Resource access: {access:,} learners per arm")
    print(f"Enrolment: {weeks} weeks, followed by 7 days for the last cohort")

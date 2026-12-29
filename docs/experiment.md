# Experiment plan

## Who enters the test?

A signed-in learner has a lesson in progress and opens the dashboard during enrolment. At the first eligible request, the service records the learner, the course and the unfinished lesson before the card renders. Each learner has an equal chance of receiving A or B. Their assignment stays the same across visits and devices.

The original lesson remains the one we measure, even if the learner starts a different course. A subsequent visit isn't a new experiment participant. The unit for both assignment and analysis is the learner.

## Timing and sensitivity

Enrolment runs for four complete weeks from 3 November 2025 up to, but not including, 1 December. Each learner has seven days from assignment. An event exactly seven days later falls outside the window. The dataset closes at 00:00 UTC on 8 December, after everyone has had the full follow-up. There's one scheduled analysis and no early stop for a promising result.

The planning baseline is 25% completion. A move to 26% is a one percentage point increase, or 4% relative. A two-sided comparison at the 5% level with 80% power needs approximately **29,821 learners per arm** for that difference. At an expected 2,500 eligible learners per day, four weeks gives about 35,000 per arm and covers each weekday equally. Assignment is random, so the actual counts needn't match.

The [calculation](../plan.py) uses the normal approximation for two independent proportions with equal planned allocation. The detectable difference describes sensitivity. It isn't a promise that the experiment will detect smaller changes or meet all rollout criteria.

## Which events count?

All rates below use the number of **assigned learners in the respective arm** as the denominator. A learner counts at most once per measure. The seven-day window applies to every measure.

| Role | Measure | Numerator |
| --- | --- | --- |
| Primary | Lesson completion | Learners with a server-confirmed completion of the original unfinished lesson, regardless of how they reached it |
| Guardrail | Resource access | Learners who successfully opened a resource for the original course, through any route |
| Diagnostic | Card reach | Learners with at least one recorded impression of the assigned version |
| Diagnostic | Action use | Learners who clicked the resume, outline or resources action on the original course card, calculated separately for each action |

Resource access matters because the redesign makes the link less prominent. The planning baseline is 12%. With a one-sided 5% test, a margin of one percentage point and no true change, the approximate requirement for 80% power is **13,058 per arm**. Completion determines the larger sample requirement.

## Checks before interpretation

- Reconcile distinct learners and assignment rows. Check assignment stability, event ownership, timestamps, duplicate event IDs and follow-up coverage.
- Test the 50:50 assignment split using a chi-squared goodness-of-fit test with one degree of freedom. A p-value below 0.001 triggers investigation, not automatic rebalancing. Check the split by enrolment day and initial device for clues.
- Compare assigned and displayed versions, missing impressions and clicks with no prior impression. A missing impression isn't proof the card failed to load. Investigate unexplained differences before recommending release.
- Keep every assignment in the main comparison. Use impression-based rates only as a diagnostic. Don't restrict completion to people who clicked Resume.

## Decision rule

Report B minus A in percentage points, with absolute counts and a two-sided 95% confidence interval for the completion difference. Use an unpooled standard error for the interval. Report relative change separately.

I'd recommend B only if the data checks are satisfactory and both conditions hold:

- The lower end of the completion interval is above zero and the observed increase is at least **0.75 percentage points**. That corresponds to 75 extra completions per 10,000 eligible learners. It is a practical threshold for the estimate, not a claim that the entire interval clears it.
- The one-sided 95% lower confidence bound for the change in resource access is above **-1 percentage point**. A non-significant decline alone doesn't establish that resource access is safe.

If either condition fails, keep A while investigating the trade-off. Distinguish evidence of harm from uncertainty about harm. The three click rates and device breakdowns help explain behaviour; none can replace a failed primary outcome. All thresholds are fictional decisions for this exercise.

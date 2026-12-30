# More learners finished a lesson. Fewer opened a course file.

I'd keep the original card for now. The full-width Resume button helped more learners finish the lesson they had in progress. The problem was what happened to the other actions on the card.

## Did the new layout meet both conditions?

The platform randomly assigned 69,279 learners to one of two layouts. A showed three equally prominent links. B put a full-width Resume button above two smaller links. I counted each learner once per outcome, including those with no recorded activity in their seven days.

| Seven-day outcome | A: 34,551 learners | B: 34,728 learners | B minus A | Relative change |
| --- | ---: | ---: | ---: | ---: |
| Finished the original lesson | 6,927 (20.05%) | 7,967 (22.94%) | +2.89 pp | +14.43% |
| Opened a file for the course | 5,419 (15.68%) | 4,511 (12.99%) | -2.69 pp | -17.18% |

Differences are in percentage points (pp), calculated before rounding. Relative changes use A as the baseline. The rates, rather than the difference in raw counts, account for the slightly different group sizes.

**Lesson completion passed.** The observed increase of 2.89 points exceeded the 0.75 point requirement. The two-sided 95% confidence interval ran from +2.28 to +3.50 points, entirely above zero. The 25% baseline in the [sample size calculation](experiment.md) was a planning assumption. The comparison uses the actual 20.05% in A. The resource baseline was also off: 12% planned against 15.68% in A. I cover both in [what I'd change in the plan](#what-id-change-in-the-plan).

**Resource access failed.** The [decision rule](experiment.md#decision-rule) required the one-sided 95% lower bound to be above -1 point. It was -3.13 points.

Failing that check can simply mean there wasn't enough data. Here there's also evidence of a decline larger than the agreed limit. A separate two-sided 95% interval for the difference runs from -3.22 to -2.17 points. Even the smaller loss in that range exceeds one point. This additional interval describes the size of the drop; it doesn't change the original rule.

## Did learners simply take a different route?

The share clicking Resources fell by 3.04 points. If learners had switched to opening files from inside the course instead, fewer clicks on the card wouldn't necessarily matter. But the share who actually opened a file fell by 2.69 points **across all routes**. We can't tell which route each learner took, but the decline wasn't confined to the dashboard link.

The share clicking Resume rose by 8.22 points. That isn't the completion gain. Some learners clicked without finishing and others finished without a recorded Resume click. The [analysis walkthrough](analysis.md) shows how those visits count. The share clicking Course outline also fell by 2.98 points. We don't have a separate measure of whether learners found the information they wanted there.

## Would I release B on desktop only?

![Resource access fell by 0.85 percentage points on desktop and 4.02 on mobile. Both one-sided lower bounds fall below the planned overall limit of minus one point.](../figures/resources.png)

| Device at assignment | A: opened a file | B: opened a file | Difference | One-sided 95% lower bound |
| --- | ---: | ---: | ---: | ---: |
| Desktop | 2,244 / 14,453 (15.53%) | 2,132 / 14,531 (14.67%) | -0.85 pp | -1.55 pp |
| Mobile | 3,175 / 20,098 (15.80%) | 2,379 / 20,197 (11.78%) | -4.02 pp | -4.58 pp |

On desktop, the estimate of -0.85 points looks acceptable against the one-point limit. The lower bound of -1.55 points means we still can't rule out a larger loss. In contrast to the overall result, the desktop comparison alone doesn't establish that the loss exceeded one point either.

The rollout rule was set for all learners, not for separate device launches. These comparisons help decide what to investigate next. A learner assigned on a phone could later open the file on a laptop, so the mobile result doesn't establish that they missed the link on a small screen.

### Would a longer desktop test settle it?

Probably not. Desktop is the closest call in this experiment. Completion rose by 3.88 points there, with an interval from +2.93 to +4.83. For every 1,000 learners assigned on desktop, about 39 more finished the lesson and about 9 fewer opened a file. The descriptive two-sided interval for file access runs from -1.68 to -0.03 points, so some loss is likely and a loss beyond the limit can't be ruled out.

With 14,500 desktop learners per version, the access rule passes only when the observed decline is smaller than 0.30 points. How many learners a desktop-only test would need depends on the true change, which we don't know.

| If the true change on desktop is | Desktop learners per version for an 80% chance of passing | Enrolment at the planned traffic |
| --- | ---: | ---: |
| No change | 16,218 | 5 weeks |
| -0.25 points | 28,642 | 8 weeks |
| -0.50 points | 64,012 | 18 weeks |
| -0.85 points, as observed | 744,625 | Nearly four years |

If the truth is anywhere near the estimate, no realistic test of this layout will pass the rule. Waiting for more data isn't the next step. Either the layout changes or the limit does.

Changing the limit is a decision for the team responsible for course materials. It might be reasonable. Thirty-nine extra completions for nine fewer file opens could be a trade they'd accept on desktop. I'd want that agreed as a desktop rule before a new test. Relaxing the limit now, for the one segment that came close, would amount to choosing the rule after seeing the result.

## What I'd change in the plan

This result was easy to call because the effects were large. The completion gain was almost three times the difference the test was sized for. When I reviewed the [plan](experiment.md) afterwards, I found three things that would have mattered with a smaller effect. The plan itself is unchanged. The [review calculations](../analysis/plan_review.py) are separate.

**The completion rule was stricter than the sample size implied.** The test was sized for 80% power to detect a one-point gain. The rule also required the observed gain to reach 0.75 points. With 35,000 learners per version, the 95% interval extends about 0.65 points either side of the estimate. Any gain of 0.75 points therefore clears zero, and the 0.75-point requirement is the one that decides.

| True gain in completion | Tests in which B would meet the completion rule |
| --- | ---: |
| None | 1.1% |
| 0.50 points | 22.3% |
| 0.75 points | 50.0% |
| 1.00 point | 77.6% |
| 1.50 points | 98.8% |

A true gain exactly at the threshold passes half the time. A larger sample doesn't change that, because the estimate is as likely to fall below the true value as above it. For an 80% chance of meeting the rule at a true gain of one point, the test needed about 43,000 learners per version, or five weeks instead of four. Detecting a true gain of 0.75 points with 80% power would have needed 52,845 per version. That is just over six weeks of traffic, or seven complete weeks.

Next time I'd size the test on the decision rule and put this table in the plan. The product owner should see how often a worthwhile change would be turned down before agreeing to the duration.

**The resource baseline was too low.** The plan assumed that 12% of learners would open a file. In A it was 15.68%. A rate closer to 50% varies more, so the requirement for the access check rises from 13,058 to 16,352 learners per version. The test enrolled more than 34,000 per version, so the conclusion stands. I'd take both baselines from recent data for the same eligibility rule and show how the requirement moves if they're wrong.

**The access limit is tighter in practice than it sounds.** With this sample, the rule passes only when the observed decline is smaller than 0.55 points.

| True change in resource access | Tests in which B would pass the access rule |
| --- | ---: |
| None | 97.6% |
| -0.50 points | 57.0% |
| -1.00 point | 5.0% |

"No more than one point lost" and "an observed loss below about half a point" describe the same rule. They don't sound the same to the team accepting the limit, so I'd show both when agreeing it.

## What carries over to the next experiment?

The most useful part of the [plan](experiment.md) was deciding in advance what would stop a release. If we'd waited until the results were available, it would have been easy to make completion the only criterion or pick the device with the smallest decline.

For the next test, the product owner and the team responsible for course materials should agree how much lost access they can accept. Analytics should translate that into a measurable limit and check whether the expected traffic is enough to evaluate it. Engineering should confirm that the assignment and file-open events work independently of the card layout.

I'd use the [experiment brief](experiment-brief.md) to record those decisions and keep the result with the plan, including the reason for retaining A.

## Next comparison

First I'd check whether files opened from the lesson player and the dashboard are recorded consistently. The [tracking checks](analysis.md#why-the-activity-log-gives-a-different-count) found clicks without preceding impressions in both versions. That doesn't explain the difference in confirmed file opens, but it's a reason to check the event sequence before assuming the link was overlooked.

I'd then compare the original card with a version that keeps a prominent Resume button and puts a clearly labelled Resources action alongside it. I'd check the layout on small screens before launch, keep assignment stable across devices and retain the same seven-day outcomes. If the team wants a desktop-only release, I'd set the desktop decision rule and sample size before starting that test.

This experiment measures lesson completion and file access. It doesn't establish whether learners understood the material, submitted an exercise or came back the following month. Those are separate questions.

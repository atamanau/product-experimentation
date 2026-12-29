# More learners finished a lesson. Fewer opened a course file.

I'd keep the original card for now. The full-width Resume button helped more learners finish the lesson they had in progress. The problem was what happened to the other actions on the card.

## Did the new layout meet both conditions?

The platform randomly assigned 69,279 learners to one of two layouts. A showed three equally prominent links. B put a full-width Resume button above two smaller links. I counted each learner once per outcome, including those with no recorded activity in their seven days.

| Seven-day outcome | A: 34,551 learners | B: 34,728 learners | B minus A | Relative change |
| --- | ---: | ---: | ---: | ---: |
| Finished the original lesson | 6,927 (20.05%) | 7,967 (22.94%) | +2.89 pp | +14.43% |
| Opened a file for the course | 5,419 (15.68%) | 4,511 (12.99%) | -2.69 pp | -17.18% |

Differences are in percentage points (pp), calculated before rounding. Relative changes use A as the baseline. The rates, rather than the difference in raw counts, account for the slightly different group sizes.

**Lesson completion passed.** The observed increase of 2.89 points exceeded the 0.75 point requirement. The two-sided 95% confidence interval ran from +2.28 to +3.50 points, entirely above zero. The 25% baseline in the [sample size calculation](experiment.md) was a planning assumption. The comparison uses the actual 20.05% in A.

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

## What I'd test next

First I'd check whether files opened from the lesson player and the dashboard are recorded consistently. The [tracking checks](analysis.md#why-the-activity-log-gives-a-different-count) found clicks without preceding impressions in both versions. That doesn't explain the difference in confirmed file opens, but it's a reason to check the event sequence before assuming the link was overlooked.

I'd then compare the original card with a version that keeps a prominent Resume button and puts a clearly labelled Resources action alongside it. I'd check the layout on small screens before launch, keep assignment stable across devices and retain the same seven-day outcomes. If the team wants a desktop-only release, I'd set the desktop decision rule and sample size before starting that test.

This experiment measures lesson completion and file access. It doesn't establish whether learners understood the material, submitted an exercise or came back the following month. Those are separate questions.

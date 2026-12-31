# Plan review: would the rule have worked for a smaller effect?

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

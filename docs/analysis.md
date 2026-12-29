# Who counts as having completed a lesson?

In this experiment, 1,014 learners assigned to A and 880 assigned to B finished their lesson without a recorded click on **Resume lesson**. A comparison of people who clicked Resume would exclude all of them. It would also compare groups selected by the very behaviour the redesign was meant to change.

## One learner, two visits

Suppose a learner opens the dashboard on their phone at 09:00 UTC on 5 November. They're halfway through lesson 2. They get version B, open the course outline and leave. Two days later they follow a bookmark on their laptop, finish lesson 2 and open an exercise file while working on lesson 3.

| Measure | What counts | Why |
| --- | --- | --- |
| Assignment | One learner in B, mobile | The first eligible visit determines the device group. |
| Resume click | No | The learner used the outline and a bookmark. |
| Lesson completion | Yes | The service recorded completion of lesson 2 within seven days. The route doesn't matter. |
| Resource access | Yes | The file belongs to the same course. It doesn't have to belong to lesson 2. |

If the completion arrived at 09:00 UTC on 12 November, it would fall exactly on the cutoff and wouldn't count. This example illustrates the rules, not an individual record from the dataset.

## Did the test reach the intended population?

The assignment service recorded 34,551 learners in A and 34,728 in B. Both groups exceeded the planned sample size. The difference of 177 learners is consistent with a random 50:50 split (chi-squared test, p = 0.50). The threshold for investigating the overall split was 0.001. I also checked enrolment by day and by initial device. These checks can flag problems with allocation, but they can't prove that the two groups were identical.

There were no duplicate assignment or event IDs, events without an assignment, or recorded clicks or impressions showing the wrong version. The last enrolment was on 30 November, so everyone had seven days before the 8 December cutoff.

## Why the activity log gives a different count

Of the 69,279 assigned learners, 1,784 had no recorded events anywhere in the log. Another 247 had activity, but none on their assigned course within their first seven days. Starting from the activity log and filtering to seven days would leave out **2,031 learners**.

I started from assignments instead. The [SQL](../analysis/experiment.sql) keeps each learner once, even if they visited several times or never returned. A missing event counts as no *recorded* success. It doesn't tell us why there was no record.

| Tracking check | A: links | B: button |
| --- | ---: | ---: |
| Assigned learners | 34,551 | 34,728 |
| No course events in seven days | 1,059 | 972 |
| No recorded card impression in seven days | 1,342 | 1,236 |
| Card clicks without a preceding impression in the same visit | 317 of 25,902 | 340 of 27,275 |

The last row counts clicks, not learners. About 1.2% of clicks in either version had no preceding impression for that card in the visit. A click without an impression is a reason to check the tracking, not to remove the learner. The logs can't distinguish every missing impression from a card that failed to load.

## Why the two decision criteria use different intervals

For each outcome I divided successful learners by all learners assigned to that version, then subtracted A's rate from B's. If a rate moves from 20% to 21%, that's **one percentage point** or **5% relative**. The decision rules use percentage points.

For lesson completion, I want to know how large the change might be in either direction. The [calculation](../analysis/run.py) uses the two observed rates to estimate the standard error of their difference. A two-sided 95% interval extends about 1.96 standard errors on either side of the estimate. Its lower end needs to be above zero. The plan also calls for an observed gain of at least 0.75 points.

For resources, the question is narrower. Can we rule out a drop of one percentage point or more in the share of learners opening a file? The one-sided 95% lower bound is the estimate minus about 1.645 standard errors. It needs to be above -1 percentage point.

Even identical observed rates needn't be enough. With 120 resource users out of 1,000 learners in each group, the estimated difference is zero but the lower bound is about -2.39 points. We couldn't rule out the loss we agreed to avoid. That's different from showing that the new version caused a loss.

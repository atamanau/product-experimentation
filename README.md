# A/B test: making Resume lesson the primary action

**Decision: retain A.** More learners finished the lesson with B, but fewer opened a course file. The [experiment plan](docs/experiment.md) required both conditions below to pass.

| Seven-day outcome | Rule agreed before the comparison | B minus A | Result |
| --- | --- | ---: | --- |
| Finished the original lesson | Gain of at least 0.75 percentage points and a two-sided 95% interval above zero | +2.89 pp (interval: +2.28 to +3.50) | Pass |
| Opened a course resource | One-sided 95% lower bound above -1 percentage point | -2.69 pp (lower bound: -3.13) | Fail |

This simulated test ran on a fictional learning platform. Over four weeks, 69,279 learners were randomly assigned to one of two course cards. Each learner had seven days of follow-up, so the last results became available a week after enrolment closed.

## Hypothesis and variants

Making **Resume lesson** more prominent might help learners finish the lesson they had in progress. The risk was that the same change would make it harder to find exercise files.

| | A: current card | B: proposed card |
| --- | --- | --- |
| Resume lesson | One of three equally prominent links | A full-width button above the other links |
| Course outline and Resources | Alongside Resume lesson | Two text links below the button |
| Lesson player, exercise files and completion rules | Unchanged | Unchanged |

Both cards lead to the same places. The test compares the two layouts as a whole. It can't tell us how much of any difference is down to the size of the button rather than the position of the other links.

## Why the extra clicks didn't settle the decision

![Resume clicks rose by 8.22 percentage points and lesson completion rose by 2.89 points. Resource access fell by 2.69 points.](figures/outcomes.png)

For every 1,000 learners assigned to B, about **29 more finished their lesson and 27 fewer opened a file**. Those figures don't cancel each other out. A learner can do both, and finishing a lesson doesn't tell us whether they had the materials they needed for the exercise.

The [decision record](docs/findings.md) explains why the smaller decline on desktop doesn't justify a separate launch, and why [a longer desktop test wouldn't settle it](docs/findings.md#would-a-longer-desktop-test-settle-it). It also covers [what I'd change in the plan](docs/findings.md#what-id-change-in-the-plan): the completion rule was stricter than the sample size calculation implied. The [experiment brief template](docs/experiment-brief.md) shows how I'd agree the rules with a product team before the next test.

## Who counts in the comparison?

The dashboard assigned 69,279 learners to A or B. Of those, 2,031 had no recorded activity on the course during their seven days. I kept them in the comparison. If a change to the layout stopped the card from loading for some learners, counting only those with a recorded impression could hide the problem.

The [analysis walkthrough](docs/analysis.md) follows one learner across two visits, checks the assignment split and explains how a completion can count even without a click on Resume.

## Reproduce the analysis

- [Setup and data dictionary](docs/data.md): generate the two logs and run the analysis locally.
- [Sample size calculation](plan.py): check why the experiment needed four weeks of enrolment.
- [SQL notebook](analysis/experiment.sql): check the tracking and reduce 232,139 events to one row per assigned learner.
- [Query results](analysis/results.md): each query with the rows it returned and the estimates calculated from them, so you can check the figures without running anything.
- [Statistical calculations](analysis/run.py): compare rates, calculate confidence bounds and check both rollout criteria.
- [Plan review](analysis/plan_review.py): how often the decision rule would be met for a range of true effects.
- [Tests](analysis/test_experiment.py): six checks on attribution windows, the assignment split and the decision bounds.

All 41 rows across the five SQL result sets matched between Databricks SQL and DuckDB.

The [simulation notes](docs/simulation.md) describe how the fictional journeys were generated. If you're analysing the data independently, leave those until after you've interpreted the results.

The [SQL notebook](analysis/experiment.sql) checks the logs and counts each learner's outcomes. The Python generates the fictional logs, runs the notebook locally in DuckDB instead of Databricks and draws the charts. It also does the statistics: the sample size calculation, the confidence intervals and the plan review.

## About this case study

At work I planned the duration of an A/B test of several actions on a dashboard, checked that it had been implemented correctly and analysed the result. That test is the starting point for this case study.

The learning platform, its data and every figure here are fictional. The learner-level design, the statistical checks, the rollout criteria and the plan review are specific to this reconstruction. I used AI assistance to develop the simulation and the Python around the SQL, run the analysis and draft the documentation. No employer code or customer data is included.

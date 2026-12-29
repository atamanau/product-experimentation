# Does a more prominent resume button help learners finish a lesson?

**Yes, but I wouldn't roll out the new card.** In this synthetic A/B test, 22.94% of learners assigned to the new layout finished their lesson within seven days, compared with 20.05% on the original layout. The share who opened a course resource fell from 15.68% to 12.99%.

For every 1,000 learners assigned to the new layout, that's about **29 more who finished their lesson and 27 fewer who opened a file**. Those figures don't cancel each other out. A learner can do both, and finishing a lesson doesn't tell us whether they had the materials they needed for the exercise.

![Resume clicks rose by 8.22 percentage points and lesson completion rose by 2.89 points. Resource access fell by 2.69 points.](figures/outcomes.png)

## What did the team change?

The dashboard on this fictional learning platform shows the most recent course, the current lesson and the learner's progress. The team wanted to make it easier to pick up an unfinished lesson. The proposed layout gave **Resume lesson** more space, but moved **Resources** and **Course outline** below it.

| | A: current card | B: proposed card |
| --- | --- | --- |
| Resume lesson | One of three equally prominent links | A full-width button above the other links |
| Course outline and Resources | Alongside Resume lesson | Two text links below the button |
| Lesson player, exercise files and completion rules | Unchanged | Unchanged |

Both cards lead to the same places. The test compares the two layouts as a whole. It can't tell us how much of any difference is down to the size of the button rather than the position of the other links.

## Why keep the original card?

The [experiment plan](docs/experiment.md) set two conditions. Completion had to improve by at least 0.75 percentage points, with a confidence interval above zero. We also needed to rule out a drop of one percentage point or more in resource access. B met the first condition and missed the second.

I'd test a version that keeps Resume prominent without putting Resources underneath it. The [findings](docs/findings.md) explain why I'd also keep A on desktop, where the observed drop was smaller.

## Who counts in the comparison?

The dashboard assigned 69,279 learners to A or B. Of those, 2,031 had no recorded activity on the course during their seven days. I kept them in the comparison. If a change to the layout stopped the card from loading for some learners, counting only those with a recorded impression could hide the problem.

The [analysis walkthrough](docs/analysis.md) follows one learner across two visits, checks the assignment split and explains how a completion can count even without a click on Resume.

## Reproduce the analysis

- [Setup and data dictionary](docs/data.md): generate the two logs and run the analysis locally.
- [Sample size calculation](plan.py): check why the experiment needed four weeks of enrolment.
- [SQL notebook](analysis/experiment.sql): check the tracking and reduce 232,139 events to one row per assigned learner.
- [Statistical calculations](analysis/run.py): compare rates, calculate confidence bounds and check both rollout criteria.

All 41 rows across the five SQL result sets matched between Databricks SQL and DuckDB.

The [simulation notes](docs/simulation.md) describe how the fictional journeys were generated. If you're analysing the data independently, leave those until after you've interpreted the results.

## About this case study

This case study draws on my experience setting up and analysing an A/B test of several actions on a dashboard. The learning platform and its data are fictional. The learner-level design, statistical checks and rollout criteria are specific to this reconstruction. I used AI assistance to develop the simulation, run the analysis and draft the documentation. No employer code or customer data is included.

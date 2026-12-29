# Does a more prominent resume button help learners finish a lesson?

The product team at a fictional online learning platform wants more learners to finish lessons they've started. One suggestion was to make **Resume lesson** the most prominent action on the dashboard.

That could get more people back into the player. But someone returning to download an exercise file now has to look below the button for **Resources**. A higher click rate on Resume wouldn't tell us whether either learner got what they came for.

## What changes?

The card shows the most recently studied course, the current lesson and the learner's progress. Some learners come back to continue watching. Others need the course outline or a file for an exercise.

| | A: current card | B: proposed card |
| --- | --- | --- |
| Resume lesson | One of three equally prominent links | A full-width button above the other links |
| Course outline and Resources | Alongside Resume lesson | Two text links below the button |
| Lesson player, exercise files and completion rules | Unchanged | Unchanged |

Both cards lead to the same places. The test compares the two layouts as a whole. It can't tell us how much of any difference is down to the size of the button rather than the position of the other links.

## How would we decide?

I'd only roll out B if more learners finished their original lesson within seven days **and** the data ruled out a drop of one percentage point or more in resource access. The [experiment plan](docs/experiment.md) sets out the thresholds and the [sample size calculation](plan.py) explains why enrolment ran for four weeks.

## Who counts in the comparison?

The dashboard assigned 69,279 learners to A or B. Of those, 2,031 had no recorded activity on the course during their seven days. I kept them in the comparison. If a change to the layout stopped the card from loading for some learners, counting only those with a recorded impression could hide the problem.

The [analysis walkthrough](docs/analysis.md) follows one learner across two visits, checks the assignment split and explains how a completion can count even without a click on Resume.

## Reproduce the analysis

- [Setup and data dictionary](docs/data.md): generate the two logs and run the analysis locally.
- [SQL notebook](analysis/experiment.sql): check the tracking and reduce 232,139 events to one row per assigned learner.
- [Statistical calculations](analysis/run.py): compare rates, calculate confidence bounds and check both rollout criteria.

All 41 rows across the five SQL result sets matched between Databricks SQL and DuckDB.

The [simulation notes](docs/simulation.md) describe how the fictional journeys were generated. If you're analysing the data independently, leave those until after you've interpreted the results.

## About this case study

This case study draws on my experience setting up and analysing an A/B test of several actions on a dashboard. The learning platform and its data are fictional. The learner-level design, statistical checks and rollout criteria are specific to this reconstruction. I used AI assistance to develop the simulation, run the analysis and draft the documentation. No employer code or customer data is included.

# Does a more prominent resume button help learners finish a lesson?

Someone who opens a course to download an exercise file might click **Resume lesson** simply because it's the largest button on the page. The click would count as engagement even if they left the lesson immediately.

The product team at a fictional online learning platform wants to know whether to change the course card that returning learners see after signing in. I'd base that decision on how many learners finish the lesson they left partway through, not on how many click the button.

## What changes?

The card shows the most recently studied course, the current lesson and the learner's progress. Some learners come back to continue watching. Others need the course outline or a file for an exercise.

| | A: current card | B: proposed card |
| --- | --- | --- |
| Resume lesson | One of three equally prominent links | A full-width button above the other links |
| Course outline and Resources | Alongside Resume lesson | Two text links below the button |
| Lesson player, exercise files and completion rules | Unchanged | Unchanged |

The destinations are identical. The experiment changes how the three actions are presented. It can't isolate the effect of button size from the effect of moving the other links.

## How would we decide?

The [experiment plan](docs/experiment.md) defines who enters the test, how long to wait and what would justify a rollout. It includes learners with no recorded card impression. Excluding them could hide a rendering problem with one version.

The [sample size calculation](plan.py) uses hypothetical planning assumptions, not the experiment results.

## Reproduce the experiment data

The [setup instructions and data dictionary](docs/data.md) cover 69,279 learner assignments and 232,139 events. The assignment log is separate from the activity log. Starting with events alone would leave out 1,784 assigned learners.

The [simulation notes](docs/simulation.md) describe how the fictional journeys were generated. If you're analysing the data independently, leave those until after you've interpreted the results.

## About this case study

This case study draws on my experience setting up and analysing an A/B test of several actions on a dashboard. The learning platform and its data are fictional. The learner-level design, statistical checks and rollout criteria are specific to this reconstruction. I used AI assistance to develop the simulation and documentation. No employer code or customer data is included.

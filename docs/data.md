# Reproduce the assignment and event logs

Run the following commands in PowerShell from the repository root. The sample size calculation uses the Python standard library. The [generator](../generate.py) also needs [PyArrow](../requirements.txt). No cloud account or external dataset is required.

```powershell
py -3.12 -m venv .venv
& '.\.venv\Scripts\python.exe' -m pip install -r requirements.txt
& '.\.venv\Scripts\python.exe' .\plan.py
& '.\.venv\Scripts\python.exe' .\generate.py
```

With Python 3.12, the pinned package and the default seed `64203`, the output in `data/experiment` is:

| File | Rows | What a row represents |
| --- | ---: | --- |
| `assignments.parquet` | 69,279 | One eligible learner at the point of assignment |
| `events.parquet` | 232,139 | One recorded event, across 96,400 observed visits |

The generator doesn't replace existing files. Use `--output .\data\repeat` for a second copy or add `--seed 17` for a different sample. The output directory is excluded from Git.

## Assignment log

| Field | Meaning |
| --- | --- |
| `learner_id` | Synthetic learner ID, stable across devices and visits. The primary key. |
| `assigned_at` | UTC timestamp of the first eligible dashboard request. |
| `variant` | Assigned course card: A for links or B for the button. |
| `initial_device` | `mobile` or `desktop` at assignment. |
| `course_id`, `lesson_id` | The course and unfinished lesson at assignment. Lesson numbers are local to a course. |

## Activity log

| Field | Meaning |
| --- | --- |
| `event_id` | Unique event identifier. Order events by `event_time` within each visit. |
| `learner_id`, `session_id` | Assigned learner and individual visit. |
| `event_time` | UTC timestamp of the event. |
| `device` | Device used on this visit. It can differ from `initial_device`. |
| `course_id`, `lesson_id` | Course and lesson in context on this visit. The lesson can advance after completion. |
| `event_name` | `card_impression`, `card_click`, `lesson_play`, `lesson_complete` or `resource_open`. |
| `displayed_variant` | Version recorded on an impression or click. Null on all other events. |
| `action` | `resume`, `outline` or `resources` for a card click. Null otherwise. |

An impression means the card was displayed. A click records the chosen action. `lesson_play` records the player starting, `lesson_complete` is a server confirmation and `resource_open` records successful access to a file. Playing a lesson or clicking Resources doesn't establish success.

## Joining the files

Use the assignment log as the population. Match events to the learner in the interval `[assigned_at, assigned_at + 7 days)`. Keep the time filter in the join or filter events before aggregating. Applying it in a `WHERE` clause after a left join can drop learners with no eligible events.

For completion, match both the course and lesson at assignment. For resource access, match the course. A later lesson on the same course can qualify for resource access but can't count as another completion of the original lesson. The [experiment plan](experiment.md) specifies how to count returning learners.

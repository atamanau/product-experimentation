# Reproduce the assignment and event logs

Run the following commands from the repository root with Python 3.12. The sample size calculation uses the Python standard library. The [generator](../generate.py) writes Parquet files with PyArrow. DuckDB runs the SQL locally. The [dependencies](../requirements.txt) are pinned. No cloud account or external data is required.

```powershell
py -3.12 -m venv .venv
& '.\.venv\Scripts\python.exe' -m pip install -r requirements.txt
& '.\.venv\Scripts\python.exe' .\plan.py
& '.\.venv\Scripts\python.exe' .\generate.py
```

The commands on this page are written for PowerShell on Windows, which is where I ran them. On macOS or Linux, create the environment with `python3.12 -m venv .venv` and use `.venv/bin/python` in place of `.\.venv\Scripts\python.exe`.

With Python 3.12, the pinned package and the default seed `64203`, the output in `data/experiment` is:

| File | Rows | What a row represents |
| --- | ---: | --- |
| `assignments.parquet` | 69,279 | One eligible learner at the point of assignment |
| `events.parquet` | 232,139 | One recorded event, across 96,400 observed visits |

The generator doesn't replace existing files. If the files already exist, skip generation. Use `--output .\data\repeat` for a second copy or add `--seed 17` for a different sample. The output directory is excluded from Git.

## Run the comparison

```powershell
& '.\.venv\Scripts\python.exe' -m unittest discover -s analysis
& '.\.venv\Scripts\python.exe' .\analysis\run.py
```

The [runner](../analysis/run.py) reads `data/experiment` by default. For another sample, pass `--data .\data\repeat`. It prints assignment and tracking checks, learner counts, percentage point differences and confidence bounds. The two decision checks apply to all learners. The device breakdown that follows is exploratory.

The resource access check uses `lower_pp`, the one-sided 95% lower bound. The separate `descriptive_low_pp` and `descriptive_high_pp` values give a two-sided 95% interval for interpreting the size of the difference.

```powershell
& '.\.venv\Scripts\python.exe' .\analysis\run.py --results .\data\results.md
& '.\.venv\Scripts\python.exe' .\analysis\plan_review.py
```

The first command writes each query, the rows it returned and the estimates to a Markdown file. With the default dataset, the output is identical to the [published results](../analysis/results.md). The second prints the [plan review](../analysis/plan_review.py): how often the decision rule would be met for a range of true effects, and what a desktop-only test would need. It was written after the results and leaves the [plan](experiment.md) unchanged.

To run the [SQL notebook](../analysis/experiment.sql) in Databricks, load the two Parquet files into a dedicated schema as `assignments` and `events`. Select that schema, set the session time zone to UTC and run the cells in order in one session. The notebook creates a temporary view, `learner_outcomes`. The confidence bounds and allocation p-values are calculated in Python, not in the SQL output.

## Recreate the figures

```powershell
& '.\.venv\Scripts\python.exe' .\analysis\run.py --charts-dir .\data\figures
```

The [chart script](../analysis/charts.py) uses the unrounded estimates from the same run. It writes `outcomes.png` and `resources.png` to the chosen directory. The command above leaves the published figures untouched.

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

The assignment log defines the population. The SQL matches events to the learner in the interval `[assigned_at, assigned_at + 7 days)`. The time filter belongs in the join. Applying it in a `WHERE` clause after a left join would drop learners with no eligible events.

For completion, match both the course and lesson at assignment. For resource access, match the course. A later lesson on the same course can qualify for resource access but can't count as another completion of the original lesson. The [experiment plan](experiment.md) specifies how to count returning learners.

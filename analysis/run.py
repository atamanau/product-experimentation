"""Check the experiment logs and estimate effects per assigned learner."""

import argparse
from math import erfc, sqrt
from pathlib import Path
from statistics import NormalDist

import duckdb


HERE = Path(__file__).resolve().parent
METRICS = ("completed", "opened_resource", "saw_card", "resume_click", "outline_click", "resources_click")


def allocation_p(a, b):
    # The Pearson statistic for a 50:50 split has one degree of freedom.
    chi2 = (a - b) ** 2 / (a + b)
    return erfc(sqrt(chi2 / 2))


def estimate(a, b, metric):
    """Return percentages and percentage-point differences, without rounding."""
    n_a, n_b = a["assigned"], b["assigned"]
    p_a, p_b = a[metric] / n_a, b[metric] / n_b
    delta = 100 * (p_b - p_a)
    result = {"A": 100 * p_a, "B": 100 * p_b, "difference_pp": delta,
              "relative_pct": delta / p_a if p_a else None}
    if metric in ("completed", "opened_resource"):
        if min(a[metric], n_a - a[metric], b[metric], n_b - b[metric]) < 10:
            raise ValueError(f"Too few observations for the normal approximation: {metric}")
        se = 100 * sqrt(p_a * (1 - p_a) / n_a + p_b * (1 - p_b) / n_b)
        half_width = NormalDist().inv_cdf(.975) * se
        if metric == "completed":
            result.update(lower_pp=delta - half_width, upper_pp=delta + half_width)
        else:
            result["lower_pp"] = delta - NormalDist().inv_cdf(.95) * se
            # Separate descriptive interval: failing the safety check alone doesn't establish harm.
            result.update(descriptive_low_pp=delta - half_width, descriptive_high_pp=delta + half_width)
    return result


def check(name, rows):
    if name == "assignment_checks":
        row = rows[0]
        if row["duplicate_or_missing_learners"] or row["invalid_assignments"] or row["enrolment_days"] != 28:
            raise ValueError(f"Assignment checks failed: {row}")
    elif name == "event_checks":
        row = rows[0]
        if not row["events_total"] or any(row[k] for k in ("duplicate_or_missing_events", "unassigned_events",
                                                           "invalid_times", "wrong_version", "invalid_events")):
            raise ValueError(f"Event checks failed: {row}")
    elif name == "allocation":
        for row in rows:
            row["split_p"] = allocation_p(row["learners_a"], row["learners_b"])
            if row["initial_device"] is None and row["enrolment_day"] is None and row["split_p"] < .001:
                raise ValueError(f"Check the assignment split before comparing outcomes: {row}")


def analyse(folder):
    cells = (HERE / "experiment.sql").read_text(encoding="utf-8").split("-- COMMAND ----------")
    results = {}
    with duckdb.connect() as db:
        db.execute("SET TimeZone='UTC'")
        for name in ("assignments", "events"):
            db.read_parquet(str(folder / f"{name}.parquet")).create_view(name)
        for cell in cells:
            result = db.execute(cell)
            label = next((line for line in cell.splitlines() if line.startswith("-- result: ")), None)
            if label:
                name = label.removeprefix("-- result: ")
                fields = [column[0] for column in result.description]
                rows = [dict(zip(fields, row, strict=True)) for row in result.fetchall()]
                check(name, rows)
                results[name] = rows

    arms = {row["variant"]: row for row in results["outcomes"] if row["initial_device"] is None}
    totals = next(r for r in results["allocation"] if r["initial_device"] is None and r["enrolment_day"] is None)
    for variant in ("A", "B"):
        arm = arms[variant]
        devices = [r for r in results["outcomes"] if r["variant"] == variant and r["initial_device"] is not None]
        if arm["assigned"] != totals[f"learners_{variant.lower()}"] or any(
            sum(row[key] for row in devices) != arm[key] for key in ("assigned", *METRICS)
        ):
            raise ValueError(f"Learner totals do not reconcile for {variant}")
    effects = {metric: estimate(arms["A"], arms["B"], metric) for metric in METRICS}
    return results, effects


def markdown(rows):
    def text(value):
        if value is None:
            return ""
        return f"{value:.3f}" if isinstance(value, float) else str(value)

    fields = list(dict.fromkeys(key for row in rows for key in row))
    right = [all(isinstance(row.get(key), (int, float)) or row.get(key) is None for row in rows) for key in fields]
    lines = ["| " + " | ".join(fields) + " |", "| " + " | ".join("---:" if r else "---" for r in right) + " |"]
    lines += ["| " + " | ".join(text(row.get(key)) for key in fields) + " |" for row in rows]
    return "\n".join(lines)


def write_results(results, effects, devices, path):
    """Pair each query with the rows it returned, like an exported notebook."""
    parts = [
        "# Query results",
        "Each query from the [SQL notebook](experiment.sql) with the rows it returned for the default dataset "
        "(seed 64203), followed by the estimates the [local runner](run.py) calculates from them. The runner "
        "writes this file with `--results`, so it can be regenerated and compared. The SQL returned the same "
        "rows in Databricks SQL. An empty device or day means the total.",
    ]
    for cell in (HERE / "experiment.sql").read_text(encoding="utf-8").split("-- COMMAND ----------"):
        lines = [line for line in cell.strip().splitlines() if line != "-- Databricks notebook source"]
        label = next((line for line in lines if line.startswith("-- result: ")), None)
        name = label.removeprefix("-- result: ") if label else "Setup: one row per assigned learner"
        parts += [f"## {name}", "```sql\n" + "\n".join(line for line in lines if line != label) + "\n```"]
        if label:
            parts.append(markdown(results[name]))
    parts += [
        "## Estimates for all learners",
        "Seven-day rates in percent, B minus A in percentage points and the relative change in percent. "
        "Completion has a two-sided 95% interval. Resource access has the one-sided 95% lower bound used for "
        "the decision (`lower_pp`) and a descriptive two-sided 95% interval.",
        markdown([{"measure": metric, **values} for metric, values in effects.items()]),
        "## Exploratory estimates by device at assignment",
        markdown([{"device": device, "measure": metric, **values}
                  for device, metrics in devices.items() for metric, values in metrics.items()]),
    ]
    path.write_text("\n\n".join(parts) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=HERE.parent / "data" / "experiment")
    parser.add_argument("--charts-dir", type=Path, help="Write the two report figures here")
    parser.add_argument("--results", type=Path, help="Write each query and its rows to a Markdown file")
    args = parser.parse_args()
    results, effects = analyse(args.data)
    for name, rows in results.items():
        print(f"\n{name}")
        print("\t".join(rows[0]))
        for row in rows:
            print("\t".join("all" if x is None else f"{x:.6g}" if isinstance(x, float) else str(x)
                            for x in row.values()))
    print("\nSeven-day rates (%), B minus A (percentage points) and relative change (%)")
    print("Completion: two-sided 95% interval. Resource access: one-sided 95% lower bound for the decision,")
    print("plus a descriptive two-sided 95% interval for the size of the change.")
    for metric, values in effects.items():
        print(metric, " ".join(f"{k}={v:+.3f}" if v is not None else f"{k}=undefined"
                               for k, v in values.items()))
    primary = effects["completed"]
    print("Completion criterion met:", primary["lower_pp"] > 0 and primary["difference_pp"] >= .75)
    print("Resource access criterion met:", effects["opened_resource"]["lower_pp"] > -1)
    devices = {}
    for device in ("desktop", "mobile"):
        arms = {r["variant"]: r for r in results["outcomes"] if r["initial_device"] == device}
        devices[device] = {key: estimate(arms["A"], arms["B"], key) for key in ("completed", "opened_resource")}
        print(f"\nExploratory comparison: assigned on {device}")
        for key, values in devices[device].items():
            print(f"{key}: A {values['A']:.2f}%, B {values['B']:.2f}%, B minus A {values['difference_pp']:+.2f} pp")
    if args.results:
        write_results(results, effects, devices, args.results)
    if args.charts_dir:
        from charts import render

        render(effects, devices, args.charts_dir)

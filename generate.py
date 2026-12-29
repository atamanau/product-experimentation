"""Create synthetic assignment and event logs for the course card experiment."""

import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

import pyarrow as pa
import pyarrow.parquet as pq


START = datetime(2025, 11, 3, tzinfo=timezone.utc)
ENROLMENT_END = START + timedelta(weeks=4)
CLOSE = ENROLMENT_END + timedelta(days=7)
TIMESTAMP = pa.timestamp("us", tz="UTC")
ASSIGNMENTS = pa.schema([
    ("learner_id", pa.int64()), ("assigned_at", TIMESTAMP), ("variant", pa.string()),
    ("initial_device", pa.string()), ("course_id", pa.int32()), ("lesson_id", pa.int32()),
])
EVENTS = pa.schema([
    ("event_id", pa.int64()), ("learner_id", pa.int64()), ("session_id", pa.int64()),
    ("event_time", TIMESTAMP), ("event_name", pa.string()), ("device", pa.string()),
    ("course_id", pa.int32()), ("lesson_id", pa.int32()), ("displayed_variant", pa.string()),
    ("action", pa.string()),
])


def write_rows(writer, rows):
    if rows:
        columns = [pa.array(values, type=field.type)
                   for field, values in zip(writer.schema, zip(*rows), strict=True)]
        writer.write_table(pa.Table.from_arrays(columns, schema=writer.schema))


def simulate(learner, assigned, variant, rng):
    device = "mobile" if rng.random() < .58 else "desktop"
    course = rng.randint(1, 32)
    lesson = rng.randint(1, 12)
    assignment = (learner, assigned, variant, device, course, lesson)
    engaged = rng.random() < .46
    current = lesson
    events = []
    visit = assigned
    for number in range(1, 6):
        if visit >= CLOSE:
            break
        session = learner * 10 + number
        if number > 1 and rng.random() < .17:
            device = "desktop" if device == "mobile" else "mobile"

        def record(name, delay, displayed=None, action=None):
            at = visit + timedelta(seconds=delay)
            if at < CLOSE:
                events.append((learner * 100 + len(events), learner, session, at, name,
                               device, course, current, displayed, action))

        # Eligibility is logged before rendering. Later visits can bypass the dashboard.
        shown = rng.random() < (.965 if number == 1 else .72)
        action = None
        if shown:
            if rng.random() >= .012:
                record("card_impression", 1, variant)
            resume = (.47 if engaged else .26) + (.08 if variant == "B" else 0)
            resource = .13 if variant == "A" else (.093 if device == "mobile" else .12)
            outline = .14 if variant == "A" else .115
            action = rng.choices(["resume", "resources", "outline", None],
                                 [resume, resource, outline, 1-resume-resource-outline])[0]
            if action:
                record("card_click", rng.randint(3, 40), variant, action)

        if rng.random() < (.91 if action == "resources" else .018):
            record("resource_open", rng.randint(45, 100))
        play_chance = {"resume": .92, "outline": .31, "resources": .07, None: .05}[action]
        if rng.random() < play_chance:
            record("lesson_play", rng.randint(110, 190))
            if rng.random() < (.52 if engaged else .32):
                record("lesson_complete", rng.randint(240, 1800))
                current += 1
        if rng.random() >= (.53 if engaged else .24):
            break
        visit += timedelta(minutes=rng.randint(90, 10 * 24 * 60))
    return assignment, events


def generate(folder, seed):
    traffic, allocation, behaviour = (Random(seed + i) for i in range(3))
    learner = 0
    with (pq.ParquetWriter(folder / "assignments.parquet", ASSIGNMENTS, compression="zstd") as enrolments,
          pq.ParquetWriter(folder / "events.parquet", EVENTS, compression="zstd") as activity):
        for day in range((ENROLMENT_END - START).days):
            assignments, events = [], []
            mean = 2600 if day % 7 < 5 else 2250
            for _ in range(round(traffic.gauss(mean, 100))):
                learner += 1
                assigned = START + timedelta(days=day, seconds=traffic.randrange(86400))
                assignment, rows = simulate(learner, assigned, allocation.choice("AB"), behaviour)
                assignments.append(assignment)
                events.extend(rows)
            write_rows(enrolments, assignments)
            write_rows(activity, events)
    print(f"Generated assignments and event histories for {learner:,} learners")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=64203)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "data" / "experiment")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output already exists. Choose a different directory with --output.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as temp:
        folder = Path(temp) / "experiment"
        folder.mkdir()
        generate(folder, args.seed)
        folder.rename(args.output)

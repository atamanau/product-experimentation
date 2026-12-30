# Query results

Each query from the [SQL notebook](experiment.sql) with the rows it returned for the default dataset (seed 64203), followed by the estimates the [local runner](run.py) calculates from them. The runner writes this file with `--results`, so it can be regenerated and compared. The SQL returned the same rows in Databricks SQL. An empty device or day means the total.

## assignment_checks

```sql
-- The denominator comes from the service that assigned the card, before any website tracking.
SELECT count(*) AS assignments_total,
       count(*) - count(DISTINCT learner_id) AS duplicate_or_missing_learners,
       count(DISTINCT CAST(assigned_at AS DATE)) AS enrolment_days,
       count(CASE WHEN variant IS NULL OR variant NOT IN ('A', 'B')
                    OR initial_device IS NULL OR initial_device NOT IN ('mobile', 'desktop')
                    OR course_id IS NULL OR lesson_id IS NULL OR assigned_at IS NULL
                    OR assigned_at < TIMESTAMP '2025-11-03 00:00:00'
                    OR assigned_at >= TIMESTAMP '2025-12-01 00:00:00'
                    OR assigned_at + INTERVAL 7 DAYS > TIMESTAMP '2025-12-08 00:00:00'
                  THEN 1 END) AS invalid_assignments
FROM assignments;
```

| assignments_total | duplicate_or_missing_learners | enrolment_days | invalid_assignments |
| ---: | ---: | ---: | ---: |
| 69279 | 0 | 28 | 0 |

## event_checks

```sql
-- Check the entire event log, including visits outside the individual seven-day windows.
SELECT count(*) AS events_total,
       count(*) - count(DISTINCT e.event_id) AS duplicate_or_missing_events,
       count(CASE WHEN a.learner_id IS NULL THEN 1 END) AS unassigned_events,
       count(CASE WHEN e.event_time IS NULL OR e.event_time < a.assigned_at
                    OR e.event_time >= TIMESTAMP '2025-12-08 00:00:00' THEN 1 END) AS invalid_times,
       count(CASE WHEN e.event_name IN ('card_impression', 'card_click')
                   AND e.displayed_variant IS DISTINCT FROM a.variant THEN 1 END) AS wrong_version,
       count(CASE WHEN e.session_id IS NULL OR e.course_id IS NULL OR e.lesson_id IS NULL
                    OR e.event_name IS NULL OR e.event_name NOT IN
                       ('card_impression', 'card_click', 'lesson_play', 'lesson_complete', 'resource_open')
                    OR (e.event_name = 'card_click' AND
                        (e.action IS NULL OR e.action NOT IN ('resume', 'outline', 'resources')))
                  THEN 1 END) AS invalid_events,
       count(CASE WHEN e.event_time >= a.assigned_at + INTERVAL 7 DAYS THEN 1 END) AS outside_follow_up
FROM events e LEFT JOIN assignments a ON e.learner_id = a.learner_id;
```

| events_total | duplicate_or_missing_events | unassigned_events | invalid_times | wrong_version | invalid_events | outside_follow_up |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 232139 | 0 | 0 | 0 | 0 | 0 | 35738 |

## allocation

```sql
-- Inspect enrolment days and initial devices separately. Later device changes don't reassign a learner.
WITH enrolled AS (
    SELECT CAST(assigned_at AS DATE) AS enrolment_day, initial_device, variant FROM assignments
)
SELECT enrolment_day, initial_device,
       count(CASE WHEN variant = 'A' THEN 1 END) AS learners_a,
       count(CASE WHEN variant = 'B' THEN 1 END) AS learners_b
FROM enrolled
GROUP BY GROUPING SETS ((), (enrolment_day), (initial_device))
ORDER BY enrolment_day NULLS FIRST, initial_device NULLS FIRST;
```

| enrolment_day | initial_device | learners_a | learners_b | split_p |
| --- | --- | ---: | ---: | ---: |
|  |  | 34551 | 34728 | 0.501 |
|  | desktop | 14453 | 14531 | 0.647 |
|  | mobile | 20098 | 20197 | 0.622 |
| 2025-11-03 |  | 1281 | 1359 | 0.129 |
| 2025-11-04 |  | 1365 | 1347 | 0.730 |
| 2025-11-05 |  | 1211 | 1174 | 0.449 |
| 2025-11-06 |  | 1280 | 1271 | 0.859 |
| 2025-11-07 |  | 1260 | 1309 | 0.334 |
| 2025-11-08 |  | 1060 | 1066 | 0.896 |
| 2025-11-09 |  | 1100 | 1120 | 0.671 |
| 2025-11-10 |  | 1262 | 1243 | 0.704 |
| 2025-11-11 |  | 1340 | 1340 | 1.000 |
| 2025-11-12 |  | 1332 | 1395 | 0.228 |
| 2025-11-13 |  | 1333 | 1346 | 0.802 |
| 2025-11-14 |  | 1142 | 1184 | 0.384 |
| 2025-11-15 |  | 1009 | 1081 | 0.115 |
| 2025-11-16 |  | 1110 | 1148 | 0.424 |
| 2025-11-17 |  | 1278 | 1321 | 0.399 |
| 2025-11-18 |  | 1164 | 1248 | 0.087 |
| 2025-11-19 |  | 1321 | 1361 | 0.440 |
| 2025-11-20 |  | 1253 | 1219 | 0.494 |
| 2025-11-21 |  | 1274 | 1179 | 0.055 |
| 2025-11-22 |  | 1133 | 1109 | 0.612 |
| 2025-11-23 |  | 1133 | 1099 | 0.472 |
| 2025-11-24 |  | 1328 | 1322 | 0.907 |
| 2025-11-25 |  | 1392 | 1361 | 0.555 |
| 2025-11-26 |  | 1258 | 1262 | 0.936 |
| 2025-11-27 |  | 1275 | 1299 | 0.636 |
| 2025-11-28 |  | 1317 | 1295 | 0.667 |
| 2025-11-29 |  | 1169 | 1128 | 0.392 |
| 2025-11-30 |  | 1171 | 1142 | 0.547 |

## Setup: one row per assigned learner

```sql
-- A click can be logged even when its impression is missing. Keep it and flag the tracking gap.
CREATE OR REPLACE TEMP VIEW learner_outcomes AS
WITH matched AS (
    SELECT a.learner_id, a.variant, a.initial_device, e.event_id, e.session_id, e.event_time,
           e.event_name, e.action, e.lesson_id = a.lesson_id AS original_lesson,
           min(CASE WHEN e.event_name = 'card_impression' THEN e.event_time END)
               OVER (PARTITION BY a.learner_id, e.session_id, e.course_id, e.lesson_id) AS first_impression
    FROM assignments a
    LEFT JOIN events e ON e.learner_id = a.learner_id AND e.course_id = a.course_id
                      AND e.event_time >= a.assigned_at
                      AND e.event_time < a.assigned_at + INTERVAL 7 DAYS
)
SELECT learner_id, variant, initial_device,
       count(event_id) AS event_count,
       max(CASE WHEN event_name = 'card_impression' THEN 1 ELSE 0 END) AS saw_card,
       max(CASE WHEN event_name = 'card_click' AND action = 'resume' THEN 1 ELSE 0 END) AS resume_click,
       max(CASE WHEN event_name = 'card_click' AND action = 'outline' THEN 1 ELSE 0 END) AS outline_click,
       max(CASE WHEN event_name = 'card_click' AND action = 'resources' THEN 1 ELSE 0 END) AS resources_click,
       sum(CASE WHEN event_name = 'card_click' THEN 1 ELSE 0 END) AS clicks,
       sum(CASE WHEN event_name = 'card_click' AND (first_impression IS NULL OR first_impression >= event_time)
                THEN 1 ELSE 0 END) AS clicks_missing_impression,
       max(CASE WHEN event_name = 'lesson_complete' AND original_lesson THEN 1 ELSE 0 END) AS completed,
       max(CASE WHEN event_name = 'resource_open' THEN 1 ELSE 0 END) AS opened_resource
FROM matched GROUP BY learner_id, variant, initial_device;
```

## tracking

```sql
SELECT variant, count(*) AS assigned,
       count(CASE WHEN event_count = 0 THEN 1 END) AS no_course_events,
       sum(1 - saw_card) AS no_impression, sum(clicks) AS click_events,
       sum(clicks_missing_impression) AS clicks_missing_impression,
       count(CASE WHEN completed = 1 AND resume_click = 0 THEN 1 END) AS completed_without_resume_click
FROM learner_outcomes GROUP BY variant ORDER BY variant;
```

| variant | assigned | no_course_events | no_impression | click_events | clicks_missing_impression | completed_without_resume_click |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 34551 | 1059 | 1342 | 25902 | 317 | 1014 |
| B | 34728 | 972 | 1236 | 27275 | 340 | 880 |

## outcomes

```sql
-- Each learner contributes at most one success per measure. Null device means the full arm.
SELECT variant, initial_device, count(*) AS assigned, sum(completed) AS completed,
       sum(opened_resource) AS opened_resource, sum(saw_card) AS saw_card,
       sum(resume_click) AS resume_click, sum(outline_click) AS outline_click,
       sum(resources_click) AS resources_click
FROM learner_outcomes
GROUP BY GROUPING SETS ((variant), (variant, initial_device))
ORDER BY initial_device NULLS FIRST, variant;
```

| variant | initial_device | assigned | completed | opened_resource | saw_card | resume_click | outline_click | resources_click |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A |  | 34551 | 6927 | 5419 | 33209 | 13520 | 5556 | 5190 |
| B |  | 34728 | 7967 | 4511 | 33492 | 16444 | 4550 | 4160 |
| A | desktop | 14453 | 2866 | 2244 | 13897 | 5629 | 2321 | 2147 |
| B | desktop | 14531 | 3445 | 2132 | 14019 | 6935 | 1929 | 2004 |
| A | mobile | 20098 | 4061 | 3175 | 19312 | 7891 | 3235 | 3043 |
| B | mobile | 20197 | 4522 | 2379 | 19473 | 9509 | 2621 | 2156 |

## Estimates for all learners

Seven-day rates in percent, B minus A in percentage points and the relative change in percent. Completion has a two-sided 95% interval. Resource access has the one-sided 95% lower bound used for the decision (`lower_pp`) and a descriptive two-sided 95% interval.

| measure | A | B | difference_pp | relative_pct | lower_pp | upper_pp | descriptive_low_pp | descriptive_high_pp |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| completed | 20.049 | 22.941 | 2.893 | 14.428 | 2.281 | 3.504 |  |  |
| opened_resource | 15.684 | 12.990 | -2.695 | -17.180 | -3.132 |  | -3.216 | -2.173 |
| saw_card | 96.116 | 96.441 | 0.325 | 0.338 |  |  |  |  |
| resume_click | 39.131 | 47.351 | 8.220 | 21.007 |  |  |  |  |
| outline_click | 16.081 | 13.102 | -2.979 | -18.524 |  |  |  |  |
| resources_click | 15.021 | 11.979 | -3.042 | -20.254 |  |  |  |  |

## Exploratory estimates by device at assignment

| device | measure | A | B | difference_pp | relative_pct | lower_pp | upper_pp | descriptive_low_pp | descriptive_high_pp |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| desktop | completed | 19.830 | 23.708 | 3.878 | 19.557 | 2.929 | 4.827 |  |  |
| desktop | opened_resource | 15.526 | 14.672 | -0.854 | -5.501 | -1.546 |  | -1.678 | -0.030 |
| mobile | completed | 20.206 | 22.389 | 2.183 | 10.806 | 1.384 | 2.983 |  |  |
| mobile | opened_resource | 15.798 | 11.779 | -4.019 | -25.438 | -4.583 |  | -4.691 | -3.346 |

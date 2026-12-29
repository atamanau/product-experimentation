-- Databricks notebook source
-- result: assignment_checks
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

-- COMMAND ----------
-- result: event_checks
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

-- COMMAND ----------
-- result: allocation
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

-- COMMAND ----------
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

-- COMMAND ----------
-- result: tracking
SELECT variant, count(*) AS assigned,
       count(CASE WHEN event_count = 0 THEN 1 END) AS no_course_events,
       sum(1 - saw_card) AS no_impression, sum(clicks) AS click_events,
       sum(clicks_missing_impression) AS clicks_missing_impression,
       count(CASE WHEN completed = 1 AND resume_click = 0 THEN 1 END) AS completed_without_resume_click
FROM learner_outcomes GROUP BY variant ORDER BY variant;

-- COMMAND ----------
-- result: outcomes
-- Each learner contributes at most one success per measure. Null device means the full arm.
SELECT variant, initial_device, count(*) AS assigned, sum(completed) AS completed,
       sum(opened_resource) AS opened_resource, sum(saw_card) AS saw_card,
       sum(resume_click) AS resume_click, sum(outline_click) AS outline_click,
       sum(resources_click) AS resources_click
FROM learner_outcomes
GROUP BY GROUPING SETS ((variant), (variant, initial_device))
ORDER BY initial_device NULLS FIRST, variant;

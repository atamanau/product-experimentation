"""Run with python -m unittest discover -s analysis."""

import unittest

import duckdb

from plan_review import learners_needed, pass_probability
from run import HERE, check, estimate


class ExperimentChecks(unittest.TestCase):
    def test_outcomes_follow_the_assignment_not_the_click(self):
        with duckdb.connect() as db:
            db.execute("SET TimeZone='UTC'")
            db.execute("""
                CREATE TABLE assignments AS
                SELECT id AS learner_id, 'A' AS variant, 'mobile' AS initial_device,
                       TIMESTAMP '2025-11-05 09:00:00' AS assigned_at, 3 AS course_id, 2 AS lesson_id
                FROM range(1, 4) r(id)
            """)
            db.execute("""
                CREATE TABLE events AS
                SELECT *, 9 AS session_id, CAST(at_time AS TIMESTAMP) AS event_time
                FROM (VALUES
                  (1, 1, '2025-11-05 09:01:00', 3, 2, 'card_click', 'resume'),
                  (2, 1, '2025-11-05 09:02:00', 3, 2, 'card_click', 'resume'),
                  (3, 1, '2025-11-12 09:00:00', 3, 2, 'lesson_complete', NULL),
                  (4, 1, '2025-11-06 10:00:00', 3, 3, 'lesson_complete', NULL),
                  (5, 1, '2025-11-06 10:10:00', 4, 2, 'lesson_complete', NULL),
                  (6, 2, '2025-11-12 08:59:59', 3, 2, 'lesson_complete', NULL),
                  (7, 2, '2025-11-06 16:45:00', 3, 3, 'resource_open', NULL)
                ) e(event_id, learner_id, at_time, course_id, lesson_id, event_name, action)
            """)
            cells = (HERE / "experiment.sql").read_text(encoding="utf-8").split("-- COMMAND ----------")
            db.execute(next(c for c in cells if "CREATE OR REPLACE TEMP VIEW learner_outcomes" in c))
            rows = db.execute("""
                SELECT learner_id, resume_click, clicks_missing_impression, completed, opened_resource
                FROM learner_outcomes ORDER BY learner_id
            """).fetchall()
            self.assertEqual(rows, [(1, 1, 2, 0, 0), (2, 0, 0, 1, 1), (3, 0, 0, 0, 0)])

    def test_unbalanced_allocation_stops_interpretation(self):
        with self.assertRaisesRegex(ValueError, "assignment split"):
            check("allocation", [{"enrolment_day": None, "initial_device": None,
                                  "learners_a": 1200, "learners_b": 800}])

    def test_equal_rates_can_still_be_inconclusive_for_resource_access(self):
        arm = {"assigned": 1000, "opened_resource": 120}
        change = estimate(arm, arm, "opened_resource")
        self.assertAlmostEqual(change["lower_pp"], -2.390, places=2)
        self.assertLess(change["lower_pp"], -1)

    def test_descriptive_interval_does_not_replace_the_one_sided_decision_bound(self):
        arm = {"assigned": 6500, "opened_resource": 780}
        change = estimate(arm, arm, "opened_resource")
        self.assertLess(change["descriptive_low_pp"], -1)
        self.assertGreater(change["lower_pp"], -1)
        self.assertGreater(change["descriptive_high_pp"], 0)

    def test_a_true_gain_at_the_threshold_meets_the_completion_rule_half_the_time(self):
        chance = pass_probability(.25, .0075, 35000, 35000, bound=0, tail=.025, minimum=.0075)
        self.assertAlmostEqual(chance, .5)

    def test_a_true_loss_at_the_margin_passes_at_the_error_rate(self):
        chance = pass_probability(.16, -.01, 20000, 20000, bound=-.01, tail=.05)
        self.assertAlmostEqual(chance, .05)
        self.assertEqual(learners_needed(.12, 0, bound=-.01, tail=.05), 13058)

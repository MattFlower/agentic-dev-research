from copy import deepcopy
from unittest import TestCase

from pair_excerpt import HERE, counts, load, validate


class PairExcerptTests(TestCase):
    def setUp(self):
        self.result = load(HERE.parent / "pair-excerpt.json")

    def test_outcomes_are_recomputable(self):
        rows = self.result["rows"]
        self.assertEqual(counts(rows), self.result["counts"])
        for row in rows:
            self.assertFalse(row["marker"])
            self.assertEqual(row["long"], row["medium"])
            if row["guards"] and row["old"] and not row["long"]:
                self.assertTrue(row["name"])
                self.assertTrue(all(job.startswith("main/") for job in row["jobs"]))

    def test_rejects_missing_or_repeated_attempt(self):
        rows = self.result["rows"]
        for bad in [rows[:-1], rows[:-1] + rows[:1]]:
            with self.assertRaises(ValueError):
                counts(bad)

    def test_controls_discriminate_name_from_diagnostics(self):
        controls = self.result["controls"]
        validate(controls)
        for key, field in [("line_cap", "medium"), ("presentation", "long"),
                           ("trap", "guards"), ("full", "marker")]:
            drift = deepcopy(controls)
            drift[key][field] = True
            with self.assertRaises(ValueError):
                validate(drift)

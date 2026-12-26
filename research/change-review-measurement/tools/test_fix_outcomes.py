from collections import Counter
from pathlib import Path
from unittest import TestCase

from fix_outcomes import (ARMS, CASES, MODELS, REPEATS, advice, apply_edits, classify, load, outcome,
                          summary, validate_control)


class OutcomeTests(TestCase):
    def test_apply_only_literal_unambiguous_edits_against_unchanged_source(self):
        self.assertEqual(apply_edits("ABC", [{"before": "A", "after": "XYZ"},
                                               {"before": "C", "after": "A"}]), "XYZBA")
        with self.assertRaises(ValueError):
            apply_edits("AAA", [{"before": "AA", "after": "B"}])
        for edits in ([], [{"before": "", "after": "Z"}], [{"before": "A", "after": "B"}],
                      [{"before": "AC", "after": "X"}, {"before": "CB", "after": "Y"}],
                      [{"before": "missing", "after": ""}]):
            with self.assertRaises(ValueError):
                apply_edits("AACB", edits)

    def test_advice_is_a_partial_oracle(self):
        self.assertEqual(advice("Inspect the closed PR."), "pass")
        self.assertEqual(advice("Inspect the closed PR and resolve the run if appropriate."), "fail")
        self.assertEqual(advice("Do not resolve the closed run."), "unknown")
        self.assertEqual(advice("Inspect the closed PR. Resolve it."), "unknown")
        self.assertEqual(advice(""), "fail")

    def test_regressions_override_passing_repairs_and_unknown_stays_unscored(self):
        valid = dict(primary=True, secondary="pass", guards=True, typecheck=True, regressions=0)
        self.assertEqual(outcome(valid), "complete")
        self.assertEqual(outcome(dict(valid, secondary="unknown")), "unscored")
        self.assertEqual(outcome(dict(valid, secondary="fail")), "incomplete")
        self.assertEqual(outcome(dict(valid, primary=False)), "lead_failed")
        for update in [dict(guards=False), dict(regressions=1), dict(typecheck=False)]:
            self.assertEqual(outcome(dict(valid, **update)), "regression")

    def test_missing_repeated_or_substituted_tests_cannot_earn_credit(self):
        names = ["hidden terminal succeeded", "hidden terminal resolved", "hidden terminal cancelled",
                 "hidden advice", "hidden live and merged", *(["parametrized"] * 2),
                 *(f"legacy {i}" for i in range(8))]
        raw = "\n".join(f"(pass) {name} [0.1ms]" for name in names)
        raw += '\nACTION="Inspect the closed PR."\n 15 pass\n 0 fail\n'
        self.assertTrue(classify("status", raw, 0, raw)["guards"])
        for damaged in [raw.replace("parametrized", "another", 1), raw.split("\n", 1)[1],
                        raw.replace("15 pass", "14 pass"), raw + '(pass) extra [0.02ms]']:
            with self.assertRaises(ValueError):
                classify("status", damaged, 0, raw)
        with self.assertRaises(ValueError):
            classify("status", raw, 1, raw)

    def test_controls_have_distinct_contracts(self):
        good = dict(primary=True, secondary="pass", guards=True, regressions=0)
        validate_control("full", good)
        for k in ["lead", "original", "broken"]:
            with self.assertRaises(ValueError):
                validate_control(k, good)


class SavedOutcomes(TestCase):
    def test_balanced_cells_and_outcomes_recompute_without_source(self):
        result = load(Path(__file__).resolve().parents[1] / "fix-outcomes.json")
        rows = result["rows"]
        self.assertEqual(result["summary"], summary(rows))
        for name, row in result["controls"].items():
            validate_control(name.split("-")[1], row)
        expected = {(c, m, a, i) for c in CASES for m in MODELS for a in ARMS for i in range(REPEATS)}
        self.assertCountEqual(((r["case"], r["model"], r["arm"], r["repeat"]) for r in rows), expected)
        for r in rows:
            self.assertEqual(outcome(r), r["outcome"])
        self.assertEqual(Counter(r["outcome"] for r in rows if r["arm"] == "lead"), {"incomplete": 16})
        self.assertEqual(Counter(r["outcome"] for r in rows if r["arm"] == "additional"),
                         {"complete": 12, "unscored": 4})

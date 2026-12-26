from collections import Counter
import json
from pathlib import Path
import tempfile
from unittest import TestCase

from handoff import CASES, INSTRUCTION, base, documents, load, packet, retrieve, windows
import handoff_actual as actual
from handoff_trial import summarize
from pair_tracking_probe import replace_once

ROOT = Path(__file__).resolve().parents[1]


class ContextTests(TestCase):
    def test_retrieval_is_deterministic_bounded_and_ignores_tests(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            names = ["src/main.ts", "src/main.test.ts", "src/tests/test.ts", "src/evals/cases.ts",
                     "test/hints.ts", "src/auth.ts", "src/a.sql", "src/view.tsx", "src/w.ts"]
            for name in names:
                p = root / name
                p.parent.mkdir(exist_ok=True, parents=True)
                p.write_text("quotaAlert reset windows\n" * 32)
            docs = list(documents(root, "src/main.ts"))
            self.assertEqual({f for f, _ in docs}, set(names[-4:]))
            a = retrieve(windows(docs), "Reset quota alert")
            self.assertEqual(a, retrieve(windows(reversed(docs)), "Reset quota alert"))
            self.assertEqual(len({x["file"] for x in a}), 3)
            self.assertTrue(all(len(x["text"]) <= 1000 for x in a))
            self.assertEqual(retrieve(windows(docs), "missing terms"), [])
            (root / "src/escape.ts").symlink_to(root / "src/main.ts")
            with self.assertRaises(ValueError):
                list(documents(root, "src/main.ts"))

    def test_context_is_only_difference_and_never_includes_expected_results(self):
        index = windows([("src/helper.ts", "quotaAlert reset()")])
        data = ("source", "requirements", {"title": "reset quota alerts"}, "related", "wrong", index)
        for arm, scenario in [("lead", None), ("related", "related"), ("misleading", "wrong")]:
            plain = packet(data, "quota", arm)
            enriched = packet(data, "quota", arm + "_context")
            hp, pp = plain.rsplit("\n", 1)
            he, pe = enriched.rsplit("\n", 1)
            self.assertEqual(hp, he)
            self.assertEqual(INSTRUCTION in he, bool(scenario))
            payload = json.loads(pe)
            self.assertTrue(payload.pop("readOnlyContext"))
            self.assertEqual(payload, json.loads(pp))
            self.assertEqual(payload.get("otherAccount"), scenario)
            self.assertEqual(payload["source"], "source")

    def test_probe_fails_on_drift(self):
        for text in ("none", "slot slot"):
            with self.assertRaises(ValueError):
                replace_once(text, "slot", "x")


class TrialTests(TestCase):
    def test_trial_recomputes_with_no_private_files(self):
        data = load(ROOT / "handoff.json")
        self.assertEqual(len(data["rows"]), 192)
        for key, result in summarize(data["rows"]).items():
            self.assertEqual(data[key], result)
        self.assertEqual(data["retrieval_fresh_gain"], 0)
        self.assertFalse(data["decisions"]["all"]["plain"]["controlled_pass"])
        self.assertTrue(data["decisions"]["all"]["context"]["controlled_pass"])
        for case in CASES:
            for kind in ("original", "lead", "full"):
                base.validate_control(kind, data["controls"][case + "-" + kind])
            trap = data["controls"][case + "-trap"]
            self.assertTrue(trap["trap_failed"] and trap["primary"] and trap["secondary"] == "pass")
        with self.assertRaises(ValueError):
            summarize(data["rows"][:-1] + data["rows"][:1])

    def test_actual_fix_scope_is_distinct_from_both_scenarios_passing(self):
        row = dict(primary=True, secondary="pass", guards=True, regressions=0,
                   typecheck=True, outcome="complete", case="quota")
        self.assertEqual(actual.classify(row), "scope_changed")
        self.assertEqual(actual.classify(dict(row, secondary="fail", outcome="incomplete")), "verified")
        self.assertEqual(actual.classify(dict(row, case="indexes", secondary="fail",
                                              outcome="incomplete")), "event_only")
        with self.assertRaises(ValueError):
            actual.classify(dict(row, guards=False))

    def test_actual_outcomes(self):
        for filename, mode in (("actual", False), ("boundary", True), ("indexes", "unpaired")):
            data = load(ROOT / ("handoff-" + filename + ".json"))
            self.assertEqual(actual.summarize(data["rows"], mode), data["summary"])
            with self.assertRaises(ValueError):
                actual.summarize(data["rows"][:-1], mode)

    def test_location_credit_and_executable_results(self):
        for sample in ("archive", "fresh"):
            data = load(ROOT / ("credit-" + sample + ".json"))
            for level, tiers in [("fix", {"fix"}), ("shown", {"fix", "ask"}), ("reported", None)]:
                tally = Counter()
                for row in data["rows"]:
                    matched = [m for m in row["matches"] if tiers is None or m["tier"] in tiers]
                    tally["named" if any(m["named"] for m in matched) else "locationOnly" if matched
                          else "missed"] += 1
                self.assertEqual(Counter(data[level]), tally)
        target = load(ROOT / "handoff-coverage.json")
        credited, = [m for r in data["rows"] if r["case"] == target["grade"]["case"]
                     for m in r["matches"] if m["tier"] == "fix"]
        self.assertFalse(credited["named"])
        self.assertEqual(credited["id"], target["grade"]["credited"])
        self.assertEqual(target["controls"]["recognizes"]["secondary"], "pass")
        self.assertFalse(target["controls"]["recognizes"]["primary"])
        self.assertEqual(target["controls"]["original"]["secondary"], "fail")
        self.assertEqual(len(target["rows"]), 8)
        for row in target["rows"]:
            self.assertTrue(row["primary"])
            self.assertEqual(row["secondary"], "fail")
            self.assertEqual(base.outcome(row), row["outcome"])

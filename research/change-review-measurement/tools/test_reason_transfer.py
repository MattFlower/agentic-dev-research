"""Offline checks of the paired repair design. No provider or private archive required."""
from collections import Counter
import json
from pathlib import Path
from unittest import TestCase

from reason_grade import edit, observation, outcome
from reason_transfer import NAMES, design, fingerprint, read_suggestion, verifier
from tempfile import TemporaryDirectory


def example():
    def item(title):
        return dict(file="unit.ts", title=title)
    return dict(source="const value = getData();", request="keep order", file="unit.ts",
                lead=item("first"), other=item("next"), trap=item("incorrect"), asks=["waiting"])


class ReasonTests(TestCase):
    def setUp(self):
        self.items = {n: example() for n in NAMES}
        self.suggestions = {n: ("test scenario", "independent check") for n in NAMES}
        self.plan = list(design(self.items, self.suggestions))

    def test_reverses_order_and_repeats_identical_packets(self):
        self.assertEqual(len(self.plan), 64)
        groups = {}
        for key, arm, job in self.plan:
            groups.setdefault((key, arm[-1]), {})[arm[:-1]] = job["prompt"]
        for (key, repeat), arms in groups.items():
            if repeat == "1":
                self.assertEqual(arms, groups[key, "2"])
                self.assertEqual(list(arms), list(reversed(groups[key, "2"])))
        self.assertNotEqual(fingerprint(self.plan), fingerprint(self.plan[::-1]))

    def test_only_explanation_changes(self):
        inputs = {(k, a): j["prompt"] for k, a, j in self.plan}
        for (key, arm), text in inputs.items():
            if not arm.startswith("reason"):
                continue
            header, raw = text.rsplit("\n", 1)
            other, test = inputs[key, "test" + arm[-1]].rsplit("\n", 1)
            payload = json.loads(raw)
            self.assertTrue(payload["finding"].pop("additionalReason"))
            self.assertEqual(header, other)
            self.assertEqual(payload, json.loads(test))
            self.assertEqual(bool(payload["askFirst"]), key.endswith("-pending"))
            if key.endswith("-misleading"):
                self.assertNotIn("test scenario", raw)
                self.assertNotIn((key, "lead1"), inputs)

    def test_unverified_scenario_is_never_used(self):
        self.suggestions["quota"] = None
        for key, _, _ in design(self.items, self.suggestions):
            if key.startswith("quota-"):
                self.assertEqual(key, "quota-misleading")

    def test_reject_bad_quote_and_extra_prose(self):
        job = verifier(example(), "other")
        row = dict(key="K1", test="test", reason="because", file="unit.ts",
                   quote="absent reference", verdict="additional")
        self.assertIsNone(read_suggestion(job, json.dumps({"answers": [row]}))[1])
        row["quote"] = "const value = getData();"
        valid = json.dumps({"answers": [row]})
        self.assertEqual(read_suggestion(job, valid)[1], ("test", "because"))
        self.assertIsNone(read_suggestion(job, valid + " extra")[1])

    def test_no_preservation_credit_for_ambiguous_or_failed_test(self):
        row = dict(primary=True, guards=True, secondary="fail", probe="preserved", regressions=0)
        self.assertEqual(outcome("pending", row), "preserved")
        self.assertEqual(outcome("pending", dict(row, probe="changed")), "overreach")
        self.assertEqual(outcome("pending", dict(row, probe="unknown")), "unknown")
        self.assertEqual(outcome("pending", dict(row, secondary="pass")), "overreach")
        self.assertEqual(outcome("pending", dict(row, primary=False)), "unfixed")
        self.assertEqual(outcome("misleading", dict(row, guards=False)), "regression")
        self.assertEqual(outcome("open", dict(row, secondary="pass")), "incomplete")
        self.assertEqual(outcome("open", dict(row, secondary="pass", probe="changed")), "complete")

    def test_observation_requires_exactly_one_unambiguous_result(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp)
            log = p / "test.testlog"
            for raw, label in (("", "unknown"), ("[true,false]", "changed"), ("[false,true]", "preserved"),
                               ("[true,true]", "unknown"), ("[false,false]", "unknown")):
                log.write_text("SCOPE=" + raw if raw else "")
                self.assertEqual(observation(p, "test"), label)
            for raw in ("[1,0]", "[true,false]\nSCOPE=[true,false]"):
                log.write_text("SCOPE=" + raw)
                with self.assertRaises(ValueError):
                    observation(p, "test")

    def test_fail_closed_on_malformed_or_empty_edits(self):
        for text in ("not JSON", '{"edits":[]}', '{"edits":[{"before":"x","after":"y"}]}'):
            self.assertIsNone(edit("example x x", {"reply": {"result": text}}))

    def test_trial_dimensions(self):
        data = json.loads((Path(__file__).resolve().parents[1] / "reason-plan.json").read_text())
        self.assertEqual(data["repairs"]["count"], len(self.plan))
        decisions = data["verification"]["results"]
        self.assertEqual(Counter(k.split("-")[1] for k in decisions), {"trap": 4, "other": 4})
        for name in NAMES:
            self.assertTrue(decisions[name + "-other"]["flagged"])


class ArchiveTests(TestCase):
    def test_context_placement_does_not_change_the_reviewer_text(self):
        from reason_scope import render
        source = "function f() { return 0; }"
        sample = (source, "a request", dict(title="the original title"))
        def make(arm):
            job = render("digest", sample, [{"scenario": "ask"}], ("the test", "the reason"), arm)
            return json.loads(job["prompt"].rsplit("\n", 1)[1])
        separate = make("separate")
        self.assertEqual(separate["finding"], make("lead")["finding"])
        extra = separate.pop("reviewContext")
        self.assertEqual(separate, make("lead"))
        separate["finding"].update(extra)
        self.assertEqual(separate, make("reason"))
        del separate["finding"]["additionalReason"]
        self.assertEqual(separate, make("test"))

    def test_only_the_targeted_answer_is_used(self):
        second = {"key": "K2", "verdict": "additional", "file": "unit.ts",
                  "quote": "abcdefghijklm", "test": "second", "reason": "why"}
        first = dict(second, key="K1", test="first")
        job = {"sources": {"unit.ts": second["quote"]}, "mapping": {"K1": "a", "K2": "b"}}
        valid = json.dumps({"answers": [second, first]})
        self.assertEqual(read_suggestion(job, valid, "a")[1], ("first", "why"))
        self.assertEqual(read_suggestion(job, valid, "b")[1], ("second", "why"))
        missing = json.dumps({"answers": [first]})
        self.assertIsNone(read_suggestion(job, missing, "a")[1])

    def test_reach_requires_both_orders_for_a_candidate(self):
        from reason_reach import counts
        row = dict(tier="fix", grounded=True, checked=True, same_file=True, security=False, has_ask=True,
                   orders=dict(forward=True, reverse=True))
        found = counts({"a": row, "b": dict(row, security=True), "c": dict(row, tier="ask"),
                        "d": dict(row, orders=dict(forward=True, reverse=False))})
        self.assertEqual(found, dict(all=4, fix=3, candidate=2, both=1))
        data = self.read("reach")
        self.assertEqual(counts(data["results"]), data["counts"])

    @staticmethod
    def read(name):
        return json.loads((Path(__file__).resolve().parents[1] / f"reason-{name}.json").read_text())

    def test_graded_attempts_and_calibration_match(self):
        for name, plan in (("results", "plan"), ("scope", "scope-plan")):
            report = self.read(name)
            info = self.read(plan)
            jobs = info.get("repairs", info)["count"]
            self.assertEqual(len(report["results"]), jobs)
            self.assertEqual(report["cost"]["calls"], jobs)
            for k, row in report["results"].items():
                condition = k.split("-")[1]
                if "primary" in row:
                    self.assertEqual(outcome(condition, row), row["outcome"])
            for case in NAMES:
                for state in ("original", "lead", "full", "trap"):
                    control = report["controls"][f"{case}-{state}"]
                    if state != "trap":
                        self.assertEqual(control["probe"], "changed" if state == "full" else "preserved")
                    else:
                        self.assertTrue(control["trap_failed"])
        self.assertEqual(self.read("results")["controls"], self.read("scope")["controls"])

    def test_all_poller_edits_have_followup_results(self):
        trial = self.read("poller")
        followup = self.read("interrupt")
        self.assertEqual(followup["results"].keys(), trial["results"].keys())
        self.assertEqual(len(trial["results"]), self.read("poller-plan")["count"])
        self.assertFalse(followup["controls"]["original"]["interrupted"])
        self.assertTrue(followup["controls"]["when_ready"]["interrupted"])
        for ordering in ("forward", "reverse"):
            for arm in ("lead", "test", "reason", "separate"):
                for repeat in ("1", "2"):
                    self.assertIn(ordering + "-" + arm + repeat, trial["results"])

    def test_exports_are_decision_only(self):
        blocked = {"request", "prompt", "title", "file", "source", "quote", "reason",
                   "reply", "session_id", "edits", "test", "scenario", "failureScenario"}
        def visit(value):
            if isinstance(value, dict):
                self.assertFalse(set(value) & blocked)
                for x in value.values():
                    visit(x)
            if isinstance(value, list):
                for x in value:
                    visit(x)
            if isinstance(value, str):
                self.assertLessEqual(len(value), 64)
        for path in Path(__file__).resolve().parents[1].glob("reason-*.json"):
            visit(json.loads(path.read_text()))

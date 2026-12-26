"""Synthetic checks plus internal consistency of the aggregate scorecards. No model calls."""
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from feedback import ARMS, DOC, diagnose, read, retry
from feedback_audit import final_object
from feedback_grade import apply, summarize
from feedback_wait import diagnostic
from discovery_witness import DOMAINS, grid, judge, ordered
from witness_transfer import domain


class RetryTests(unittest.TestCase):
    def test_information_boundaries(self):
        job = 'Fix\n' + json.dumps(dict(request="task", source="old line\n", assignment=["a"]))
        failure = {"name": "edge case"}
        variants = {}
        for arm in ARMS:
            text = retry(job, "old line\n", "new line\n", failure, "body", arm)["prompt"]
            data = json.loads(text[text.index('{"request": '):])
            self.assertEqual(data["source"], "new line\n")
            self.assertIn("-old line", data["previousDiff"])
            self.assertEqual(data.pop("existingTest", None), "body" if arm == "source" else None)
            self.assertEqual(data.pop("testFailure", None), failure if arm != "blind" else None)
            variants[arm] = data
        self.assertEqual(variants["blind"], variants["source"])
        self.assertEqual(variants["blind"], variants["error"])
        with self.assertRaises(ValueError):
            retry(job, "wrong", "edited", failure, "body", "source")

    def test_edit_uses_failed_source(self):
        prompt = 'Instructions\n{"request": "demo", "source": "B"}'
        def record(edits):
            return dict(reply=dict(result=json.dumps(dict(edits=edits))))
        self.assertEqual(apply(prompt, record([])), (None, "abstain"))
        self.assertEqual(apply(prompt, record([dict(before="A", after="C")])), (None, "invalid"))
        self.assertEqual(apply(prompt, record([dict(before="B", after="C")])), ("C", None))

    def test_failure_excludes_private_dump_and_requires_matching_line(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            rows = [dict(title="a", path="unit.test.ts", body='test("a", fn)')]
            (root / "unit.test.ts").write_text("header\n" + rows[0]["body"])
            output = ('error: expect(received).toThrow(expected)\nExpected substring: "bad: item"\n'
                      'Received function did not throw\nReceived value: do not copy\n/tmp/unit.test.ts:2:9')
            failure, body = diagnose(root, "unit.test.ts", rows, ["a"], output)
            self.assertEqual(failure["expectedThrowContaining"], "bad: item")
            self.assertNotIn("do not copy", str(failure))
            self.assertNotIn("/tmp/", str(failure))
            self.assertEqual(body, rows[0]["body"])
            with self.assertRaises(ValueError):
                diagnose(root, "unit.test.ts", rows, ["a"], output.replace(":2:", ":1:"))

    def test_timeout_and_mismatch_are_distinct(self):
        raw = ('(fail) routing bounded slot waits > first\n  ^ this test timed out after 100ms.\n'
               'Expected: "first/m"\nReceived: "next/m"\n(fail) routing bounded slot waits > second\n')
        self.assertIn("timed out", diagnostic(raw, "first", "test")["result"])
        self.assertEqual(diagnostic(raw, "second", "test")["expected"], "first/m")

    def test_no_dropping_unmatched_attempts(self):
        with self.assertRaises(ValueError):
            summarize(dict(one=dict(blind=dict(status="invalid"))))
        with self.assertRaises(ValueError):
            summarize({})


class DiscoveryTests(unittest.TestCase):
    def test_counterexample_must_reproduce_both_directions(self):
        def check(text):
            return judge(text, [[3, True]], [True], [False])
        good = '{"input":[3,true],"actual":true,"expected":false}'
        self.assertEqual(check(good), "confirmed")
        self.assertEqual(check(good.replace("3,true", "3,1")), "invalid")
        self.assertEqual(check(good.replace("3,true", "4,true")), "invalid")
        self.assertEqual(check('{"input":[3,true],"actual":false,"expected":true}'), "false")
        self.assertEqual(check('{"unknown":true}'), "unknown")
        self.assertEqual(check('{"clear":true}'), "miss")
        self.assertEqual(check('{"clear":1}'), "invalid")
        self.assertEqual(check('{"clear":true,"clear":true}'), "invalid")
        self.assertEqual(check("reason\n"+good), "invalid")
        self.assertEqual(check(final_object("reason\n```json\n"+good+"\n```")), "confirmed")
        with self.assertRaises(ValueError):
            final_object(good+"\ntrailing text")

    def test_reversal_and_multiplicity(self):
        rows = [(False,0,True), (False,1,False), (True,0,False), (True,1,True)]
        self.assertEqual(ordered(rows, 2), [True,False])
        for invalid in (rows[:-1], rows+[rows[0]], rows[:-1]+[(True,1,False)], rows[:-1]+[(True,1,1)]):
            with self.assertRaises(ValueError):
                ordered(invalid, 2)

    def test_transfer_matches_original_observations(self):
        pilot = read(DOC / "witness-plan.json")["observations"]
        larger = read(DOC / "witness-transfer-plan.json")["observations"]
        for name in DOMAINS:
            _, inputs, _, spec = domain(name)
            self.assertEqual(larger[name]["expected"], spec)
            self.assertEqual(larger[name]["full"], spec)
            self.assertNotEqual(larger[name]["trap"], spec)
            self.assertNotEqual(larger[name]["original"], spec)
            for i, values in enumerate(grid(name)):
                if name == "quota":
                    values = [[values[0],False], values[1]]
                elif name == "excerpt":
                    values = values + ["capture"]
                for key in ("expected", "original", "full"):
                    self.assertEqual(pilot[name][key][i], larger[name][key][inputs.index(values)])


class Results(unittest.TestCase):
    def test_retry_counts(self):
        upgrades = read(DOC / "feedback-results.json")
        wait = read(DOC / "feedback-wait-results.json")
        self.assertEqual(upgrades["total"]["calls"], 105)
        self.assertEqual(wait["total"]["calls"], 9)
        for block in [*upgrades["tasks"].values(), wait]:
            self.assertEqual(summarize(block["results"])["arms"],block["arms"])
            self.assertEqual(summarize(block["results"])["paired"],block["paired"])
            for row in block["results"].values():
                for answer in row.values():
                    if answer["status"] == "tested":
                        self.assertEqual(answer["complete"], all(answer[k] for k in ("primary","guards","existing")))
                        if answer["extended"]:
                            self.assertTrue(answer["complete"])

    def test_strict_and_posthoc_kept_separate(self):
        strict = read(DOC / "witness-results.json")
        parsed = read(DOC / "feedback-audit.json")["final_lines"]
        self.assertEqual(strict["usage"]["calls"],20)
        self.assertEqual(set(strict["results"]), set(parsed))
        errors = Counter()
        for key, row in strict["results"].items():
            for arm, outcome in row.items():
                if outcome == "invalid":
                    errors[arm] += 1
                else:
                    self.assertEqual(outcome, parsed[key][arm])
        self.assertEqual(errors, {"trace":4})

    def test_witness_denominators(self):
        for stem, variants, arms in (
            ("witness", ("full","original"), {"plain","trace"}),
            ("witness-transfer", ("full","original","trap"), {"request","policy"}),
        ):
            plan = read(DOC / (stem+"-plan.json"))
            data = read(DOC / (stem+"-results.json"))
            expected = {case+"-"+variant for case in DOMAINS for variant in variants}
            self.assertEqual(set(data["results"]), expected)
            self.assertEqual(data["usage"]["calls"], len(expected)*len(arms))
            self.assertEqual(data["usage"]["calls"], plan["prompts"]["count"])
            for key, row in data["results"].items():
                self.assertEqual(set(row), arms)
                possible = {"unknown","invalid","false"}
                possible |= {"clear"} if key.endswith("-full") else {"confirmed","miss"}
                self.assertTrue(set(row.values()) <= possible)

    def test_red_baseline_cannot_claim_detection(self):
        for row in read(DOC / "selector-transfer.json").values():
            self.assertEqual(row["calibrated"],4)
            if row["selected"]:
                outcomes = row["failures"]
                if outcomes["original"] != 0:
                    self.assertEqual(list(outcomes), ["original"])
                else:
                    self.assertEqual(set(outcomes), {"original","full","trap"})

    def test_matched_comparison(self):
        astra = read(DOC / "astra-feedback-results.json")
        self.assertEqual(astra["total"]["calls"], read(DOC / "astra-feedback-plan.json")["count"])
        self.assertEqual(astra["discovery"]["usage"]["calls"],20)
        self.assertEqual(set(astra["discovery"]["results"]),set(read(DOC / "witness-results.json")["results"]))
        opus = dict(read(DOC / "feedback-results.json")["tasks"], wait=read(DOC / "feedback-wait-results.json"))
        for task in opus:
            matched = sorted(opus[task]["results"])[:3]
            self.assertEqual(sorted(astra[task]["results"]), matched)
            self.assertEqual(summarize(astra[task]["results"])["arms"],astra[task]["arms"])
            for block in [opus[task],astra[task]]:
                for key in matched:
                    for outcome in block["results"][key].values():
                        self.assertEqual(outcome.get("complete"),outcome.get("extended"))

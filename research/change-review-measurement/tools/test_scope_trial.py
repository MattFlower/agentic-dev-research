"""Offline checks of the behavioral/scope comparison, using fabricated requests and source."""
import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from frontier_verify import packet, VERIFY
from scope_trial import SPLIT, plan, render, score_packet, score_row
from scope_transfer import inputs, PINS


class ScopeTrialTests(TestCase):
    def setUp(self):
        self.source = "if (ready) send(message)"
        item = {"file": "demo.ts"}
        block = dict(items={"a": dict(lead=item, other=item), "b": dict(lead=item, other=item)},
                     controls={}, sources={"demo.ts": self.source}, request="do the work")
        self.job = packet(block, ["a"])
        self.batch = packet(block, ["a", "b"])
        self.answer = dict(key="K1", file="demo.ts", quote=self.source, reason="condition",
                           behavior="observed", scope="change", test="input and result")

    def evaluate(self, **fields):
        return score_row(json.dumps(dict(answers=[self.answer | fields])), self.job, "split")

    def test_preserve_ask_and_change_leave_the_trace_intact(self):
        for label in ("preserve", "ask", "change"):
            row = self.evaluate(scope=label)
            self.assertTrue(row["traced"] and row["consistent"])
            self.assertEqual(row["flagged"], label == "change")

    def test_require_a_real_test_and_quote_for_flags(self):
        for fields in (dict(file="wrong.ts"), dict(quote="send"), dict(test=" "),
                       dict(quote=self.source + "."), dict(behavior="absent")):
            row = self.evaluate(**fields)
            self.assertFalse(row["flagged"] or row["traced"])
        self.assertFalse(self.evaluate(behavior="absent", test="", scope="preserve")["consistent"])
        self.assertTrue(self.evaluate(behavior="same", test="", scope="none")["consistent"])

    def test_diagnosis_never_rescues_a_bad_reply(self):
        raw = json.dumps(dict(answers=[self.answer]))
        fenced = "```json\n" + raw + "\n```"
        self.assertTrue(score_row(fenced, self.job, "split")["flagged"])
        row = score_row(fenced + "\nMore words", self.job, "split")
        self.assertTrue(row["trailing_text"])
        self.assertEqual(row["shape"], "invalid")
        self.assertFalse(row["flagged"])

    def test_incomplete_or_malformed_batch_rejects_every_row(self):
        for other in ([], [self.answer], [dict(self.answer, key="K2", scope="maybe")]):
            raw = json.dumps(dict(answers=[self.answer, *other]))
            rows = score_packet(raw, self.batch, "split")
            self.assertEqual(set(rows), {"a", "b"})
            self.assertTrue(all(r["shape"] == "invalid" for r in rows.values()))
        bad = '{"K1":{}, "K1":{}}'
        self.assertEqual(score_row(bad, self.job, "split")["shape"], "invalid")

    def test_order_and_evidence(self):
        jobs = {"abc": self.job, "def": self.batch}
        for job in jobs.values():
            self.assertEqual(render(job, "joint")["prompt"][len(VERIFY):],
                             render(job, "split")["prompt"][len(SPLIT):])
        for name in jobs:
            first, second = [arms for k, _, arms in plan(jobs) if k == name]
            self.assertEqual(first, second[::-1])

    def test_only_intended_factors_change(self):
        with patch("scope_transfer.source", return_value=lambda a, b: "source\n"):
            jobs = inputs(Path(), Path())
        self.assertEqual(len(jobs), 16)
        for name in PINS:
            def data(condition):
                prompt = jobs[name+"-"+condition]["prompt"]
                self.assertNotIn("finish(", prompt)
                return json.loads(prompt[len(VERIFY):])
            base = data("change")
            self.assertEqual(set(base), {"request", "items", "sources"})
            for policy in ("neutral", "preserve"):
                alternate = data(policy)
                self.assertNotEqual(base["request"], alternate["request"])
                self.assertEqual(base, alternate | {"request": base["request"]})
            fixed = data("fixed")
            self.assertNotEqual(base["sources"], fixed["sources"])
            self.assertEqual(base, fixed | {"sources": base["sources"]})

    def test_exposing_a_collaborator_only_appends_source(self):
        with patch("scope_transfer.source", return_value=lambda a, b: "source\n"):
            base = inputs(Path(), Path())
            visible = inputs(Path(), Path(), visible=True)
        self.assertEqual(len(visible), 8)
        for name, job in visible.items():
            original = base[name.removeprefix("visible-")]
            after, before = (json.loads(x["prompt"][len(VERIFY):]) for x in (job, original))
            self.assertEqual(after | {"sources": before["sources"]}, before)
            self.assertTrue(after["sources"]["excerpt.ts"].startswith(before["sources"]["excerpt.ts"]))
            self.assertNotIn("finish(", job["prompt"])

    def test_distinguishing_repairs_requires_both_sides(self):
        from scope_stats import patch_hits
        before = self.evaluate()
        after = self.evaluate(behavior="absent", test="", scope="none")
        invalid = {"shape": "invalid", "exact": False, "flagged": False}
        trials = {"x-fail": {"split": [before, before]}, "x-pass": {"split": [after, invalid]}}
        self.assertEqual(patch_hits(trials, "split", "flagged")["x-fail"], 1)
        after["consistent"] = False
        self.assertEqual(patch_hits(trials, "split", "flagged")["x-fail"], 0)

    def test_mixed_probe_separates_list_and_detail_reads(self):
        path = Path(__file__).resolve().parents[1] / "scope-mixed.json"
        results = json.loads(path.read_text())
        for name, row in results.items():
            self.assertEqual(row["repeat"], [int(name not in ("list", "both"))]
                             + [int(name not in ("detail", "both"))] * 3)
            self.assertEqual(row["primary"], name in ("list", "both"))
            self.assertEqual(row["secondary"] == "pass", name in ("detail", "both"))
            self.assertTrue(row["oneNotice"] and row["recovered"] and row["guards"])
            self.assertEqual(row["regressions"], 0)

    def test_narrow_intervention_cannot_edit_the_evidence(self):
        from scope_assertion import prompt, QUESTION
        for job in (self.job, self.batch):
            edited = prompt(job)
            self.assertEqual(edited["prompt"].count(QUESTION), 1)
            self.assertEqual(edited["prompt"].replace(QUESTION + "\n", ""), job["prompt"])
            self.assertEqual(edited["mapping"], job["mapping"])

    def test_scope_export_coverage(self):
        from scope_stats import assertion_groups
        root = Path(__file__).resolve().parents[1]
        def read(name):
            return json.loads((root / f"scope-{name}.json").read_text())["results"]
        cohort = {k: read(k) for k in ("trial", "transfer", "batches")}
        data = read("assertion")
        groups, hits = assertion_groups(data, cohort)
        self.assertEqual(len(hits), 5)
        self.assertEqual(sum(map(len, groups.values())), 108)
        self.assertEqual(len(groups["batches", "covered"]), 32)
        data["batches"].popitem()
        with self.assertRaises(ValueError):
            assertion_groups(data, cohort)

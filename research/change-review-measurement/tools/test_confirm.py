"""Offline invariants for the second-account confirmation and repair comparisons."""
import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from confirm import CONDITIONS, check_plan, fixer, verifier
from confirm_cases import Case, EXPECTED
from confirm_handoff import evidence_arms, suggestion
from confirm_present import NOW, present
from confirm_repair import assess
from confirm_stats import matched, saved, summarize, totals
from frontier_verify import VERIFY
from scope_assertion import QUESTION


def example():
    return Case("request", "missing lead", "other claim", "same lead", "false advice",
                "const first = 42; const second = 17;", ("42", "41"), ("17", "16"), "hidden tests")


class ConfirmationTests(TestCase):
    def test_calibration_controls(self):
        suite = saved("confirm-calibration")
        guard = saved("confirm-guards")
        self.assertEqual(guard.keys(), suite.keys())
        self.assertEqual(len(suite), 6)
        for name, row in suite.items():
            for state, (lead, other) in EXPECTED.items():
                self.assertEqual(row[state], dict(primary=lead, observed=other, guard=True))
            self.assertEqual(guard[name], dict(primary=True, observed=True, guard=False, outcome="regression"))

    def test_independent_edits(self):
        case = example()
        for state, (lead, other) in EXPECTED.items():
            self.assertEqual("42" in case.version(state), lead)
            self.assertEqual("17" in case.version(state), other)

    def test_prompts_are_frozen_except_for_the_intended_additions(self):
        case = example()
        for condition in CONDITIONS:
            a = verifier(case, condition, "original")
            b = verifier(case, condition, "question")
            c = present(b)
            self.assertTrue(a["prompt"].startswith(VERIFY))
            self.assertEqual(b["prompt"].replace(QUESTION + "\n", ""), a["prompt"])
            self.assertEqual(c["prompt"].replace(NOW, ""), b["prompt"])
            self.assertNotIn(case.test, c["prompt"])
            self.assertEqual(list(a["mapping"]), ["K1"])
        with self.assertRaises(ValueError):
            present(a)

    def test_pair_design_holds_fixer_constant(self):
        case = example()
        first, second = [fixer(case, arm)["prompt"] for arm in ("lead", "partner")]
        header, data = first.rsplit("\n", 1)
        prefix, extra = second.rsplit("\n", 1)
        self.assertEqual(header, prefix)
        value = json.loads(extra)
        self.assertEqual(value["finding"].pop("additionalCheck"), case.other)
        self.assertEqual(value, json.loads(data))
        self.assertNotIn(case.test, second)
        self.assertEqual(value["source"], case.version("both"))

    def test_digests_cover_every_intervention(self):
        cases = {str(i): example() for i in range(6)}
        for stage, count in (("verify", 120), ("repair", 24)):
            before = check_plan(cases, stage)
            self.assertEqual(before["count"], count)
            changed = example().__dict__ | {"request": "other request"}
            self.assertNotEqual(before, check_plan(cases | {"3": Case(**changed)}, stage))

    def test_handoff_rejects_bad_evidence(self):
        job = verifier(example(), "both", "question")
        entry = dict(key="K1", verdict="additional", reason="path", file="unit.ts",
                     test="another check", quote="unavailable line")
        raw = json.dumps({"answers": [entry]})
        self.assertEqual(suggestion(job, raw, "pair"), "")
        self.assertEqual(suggestion(job, "junk", "pair"), "")
        with self.assertRaises(ValueError):
            evidence_arms(job, raw, "pair", fixer(example(), "lead"))

    def test_quote_and_reason_are_separate(self):
        job = verifier(example(), "both", "question")
        row = dict(key="K1", verdict="additional", reason="separate branch", file="unit.ts",
                   test="a different test", quote="const first = 41;")
        raw = json.dumps({"answers": [row]})
        arms = evidence_arms(job, raw, "pair", fixer(example(), "lead"))
        test, why, source = [json.loads(arms[k]["prompt"].rsplit("\n", 1)[1])["finding"]
                             for k in ("test1", "reason1", "quote1")]
        self.assertEqual(arms["test1"], arms["test2"])
        self.assertEqual(test["additionalCheck"], row["test"])
        self.assertEqual(why, test | {"additionalReason": row["reason"]})
        self.assertEqual(source, why | {"additionalSource": dict(file=row["file"], quote=row["quote"])})

    def test_malformed_patch_cannot_get_credit(self):
        with patch("confirm_repair.grade") as run:
            for raw in ('{"edits":[]}', 'prose\n{"edits":[]}', '{"edits":[{"before":"bad","after":"x"}]}'):
                self.assertEqual(assess(example(), raw)["outcome"], "invalid")
            run.assert_not_called()

    def test_abstention_is_not_a_correct_negative(self):
        positive = {"flagged": True}
        rows = {"x-partial": [positive, positive],
                "x-complete": [dict(exact=True, verdict="uncertain"), dict(exact=False, verdict="unsupported")]}
        self.assertEqual(matched(rows), {"x": 0})

    def test_export_denominators(self):
        verify = saved("confirm-verify")["results"]
        for arm in ("original", "question"):
            counts, pairs = summarize({k: v[arm] for k, v in verify.items()})
            self.assertEqual(sum(g["items"] for g in counts.values()), 60)
            self.assertEqual(len(pairs), 6)
        for name, arms, n in (("repair", ("lead", "partner"), 12),
                              ("handoff", ("lead", "original", "question"), 4)):
            groups = totals(saved("confirm-" + name)["results"], arms, False)
            self.assertTrue(all(sum(c.values()) == n for c in groups.values()))

    def test_unexpected_revision_aborts_before_reading_source(self):
        from scope_fixtures import source
        with patch.object(Path, "read_text", return_value=json.dumps({"cases": [
                {"id": "review-001", "head": "a" * 40, "split": "test"}]})):
            with patch("scope_fixtures.subprocess.check_output") as git:
                with self.assertRaises(ValueError):
                    source(Path(), Path(), "x", {"x": ("001", "x.ts", "")})
                git.assert_not_called()

    def test_followup_coverage(self):
        from scope_stats import assertion_groups
        followup = saved("confirm-present")["results"]
        self.assertEqual(followup["new"].keys(), saved("confirm-verify")["results"].keys())
        counts, _ = summarize(followup["new"])
        self.assertEqual(sum(v["items"] for v in counts.values()), 60)
        old = {k: saved("scope-" + k)["results"] for k in ("trial", "batches", "transfer")}
        groups, _ = assertion_groups(followup, old)
        self.assertEqual(sum(map(len, groups.values())), 108)
        evidence = saved("confirm-evidence")
        self.assertEqual(evidence["cost"]["calls"], 24)
        self.assertEqual(evidence["results"].keys(), saved("confirm-handoff")["results"].keys())
        summed = totals(evidence["results"], ("test", "reason", "quote"), True)
        self.assertTrue(all(sum(v.values()) == 8 for v in summed.values()))

    def test_no_raw_provider_data_in_exports(self):
        forbidden = {"reply", "prompt", "reason", "source", "file", "quote", "edits", "request", "session_id"}
        def check(obj):
            if isinstance(obj, dict):
                self.assertFalse(set(obj) & forbidden)
                for value in obj.values():
                    check(value)
            elif isinstance(obj, list):
                for value in obj:
                    check(value)
            elif isinstance(obj, str):
                self.assertLessEqual(len(obj), 64)
        for name in ("verify", "repair", "present", "evidence", "handoff", "calibration", "guards", "plan"):
            check(saved("confirm-" + name))

    def test_second_probe_covers_each_ci_patch_once(self):
        from confirm_ci import registration
        data = saved("confirm-ci")
        self.assertEqual(len(data["controls"]), 4)
        labels = set()
        for name in ("handoff", "evidence"):
            rows = saved("confirm-" + name)["results"]
            for key, arms in rows.items():
                if key.startswith("ci-"):
                    labels.update(key + "-" + v["used"] for v in arms.values())
        self.assertEqual(labels, data["results"].keys())
        self.assertEqual(len(labels), 17)
        original = Path(__file__).with_name("repair_ci.ts").read_text()
        adjusted = registration(original)
        self.assertEqual(sum(x != y for x, y in zip(original.splitlines(), adjusted.splitlines(), strict=True)), 1)
        with self.assertRaises(ValueError):
            registration(adjusted)

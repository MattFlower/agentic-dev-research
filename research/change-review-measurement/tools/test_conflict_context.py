from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from claim_audit import DATA, load
from conflict_context import (PROMPT, counts, excerpts, lines, supplemented, summarize,
                              trials, verify)


class ContextTests(TestCase):
    def test_non_dev_definitions_rejected_before_collecting_claims(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            (root / "dev.json").write_text(json.dumps({"cases": [{"split": "other"}]}))
            with self.assertRaisesRegex(ValueError, "Only dev cases"):
                list(trials(root, root, "context"))

    def test_local_excerpt_overlaps_keep_original_numbers_and_gaps(self):
        with patch("conflict_context.lines", return_value=[str(i) for i in range(1, 301)]):
            f = lambda i: {"file": "test", "line": i}
            result = excerpts({"P1": [f(1), f(3)], "P2": [f(299), f(300)]}, None, None)
            self.assertEqual(result["test"].splitlines(),
                             [f"{i} {i}" for i in [*range(1, 64), *range(239, 301)]])
            for edge in (0, 301):
                with self.assertRaises(ValueError):
                    excerpts({"P1": [f(edge), f(1)]}, None, None)
        for name in ("evals/test", "/tmp/test", "../test"):
            with self.assertRaises(ValueError):
                lines(".", "HEAD", name)

    def test_supplement_only_appends_the_lost_scenario(self):
        original = dict(title="raw", failureScenario="first and second", evidence=None)
        shown = dict(title="lead", failureScenario="first", evidence="excerpt")
        groups = [("original", "case", {"P1": [original, shown]}, {}),
                  ("displayed", "case", {"P1": [shown, shown]}, {})]
        with patch("conflict_context.cohorts", return_value=groups):
            (_, _, packet, _), = supplemented(None)
            self.assertEqual(packet["P1"], [dict(shown, additionalScenario="first and second"), shown])
            self.assertNotIn("additionalScenario", shown)

    def test_reverse_changes_both_orders_and_only_code_has_excerpts(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            (root / "dev.json").write_text(json.dumps({"cases": [dict(split="dev", id="a", head="H")]}))
            pairs = {"P1": [1, 2], "P2": [3, 4]}
            with patch("conflict_context.cohorts", return_value=[("archive", "a", pairs, {})]), \
                    patch("conflict_context.excerpts", return_value={"file": "1 x"}):
                jobs = list(trials(root, ".", "context"))
            self.assertEqual(len(jobs), 4)
            for path, packet, _ in jobs:
                self.assertTrue(packet.startswith(PROMPT))
                data = json.loads(packet[len(PROMPT):])
                self.assertEqual("excerpts" in data, ".code." in path.name)
                actual = list(data["items"].items())
                expected = [("P2", [4, 3]), ("P1", [2, 1])] if ".reverse." in path.name else list(pairs.items())
                self.assertEqual(actual, expected)

    def test_cannot_score_stale_input_or_duplicate_keys(self):
        with TemporaryDirectory() as d:
            file = Path(d) / "test.txt"
            packet = PROMPT + json.dumps(dict(items=dict(P1=[], P2=[])))
            file.write_text(packet)
            with self.assertRaisesRegex(ValueError, "Changed input"):
                verify(file, packet + " ")
            file.with_suffix(".log").write_text("model: gpt-6.1-terra\nsandbox: read-only\nreasoning effort: medium")
            row = dict(key="P1", verdict="same", why="reason")
            file.with_suffix(".json").write_text(json.dumps(dict(answers=[row, row])))
            with self.assertRaisesRegex(ValueError, "duplicate"):
                verify(file, packet)

    def test_retains_disputes_and_counts_distinct_cases(self):
        a = dict(case="x", verdict="disputed", text_forward="same", text_reverse="same")
        b = dict(a, verdict="partial", text_reverse="partial")
        self.assertEqual(counts([a, b], "text", "forward"), dict(warnings=2, cases=1,
                         verdicts={"disputed": 1, "partial": 1}))
        self.assertEqual(counts([a, b], "text", "both")["verdicts"], {"disputed": 1})

    def test_strict_policy_does_not_change_reviewer_lists(self):
        from conflict_context import policy_prompts
        from pairing_trial import BASE
        schema = '{ "pairs": [ { "a": "A1", "b": "B2" } ] }'
        original = BASE + "# Reviewer A\nItem A\n# Reviewer B\nItem B\n" + schema
        variants = policy_prompts(original)
        self.assertEqual(original, variants["base"])
        self.assertTrue(variants["strict"].endswith(original[len(BASE):]))
        self.assertIn(original[len(BASE):-len(schema)], variants["audit"])
        self.assertIn('"partial"', variants["audit"])
        with self.assertRaises(ValueError):
            policy_prompts(original + schema)


class SavedContextTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.study = load(DATA.parent / "conflict-context.json")

    def test_summary_and_coverage(self):
        rows = self.study["rows"]
        self.assertEqual(summarize(rows), self.study["summary"])
        self.assertEqual(sum(t["calls"] for t in self.study["timing"].values()), 154)
        archive = {(r["case"], r["key"]): r["verdict"] for r in rows
                   if r["source"] == "archive" and r["group"] == "exact"}
        isolated = {(r["case"], r["key"]): r["verdict"] for r in rows if r["source"] == "isolated"}
        self.assertEqual(len(archive), 32)
        self.assertEqual(isolated, archive)
        self.assertEqual(len({r["packet"] for r in rows if r["source"] == "isolated"}), 23)
        self.assertEqual(Counter(archive.values()), {"same": 8, "partial": 2, "distinct": 16, "disputed": 6})

    def test_supplement_restores_pending_vs_missing(self):
        rows = {r["source"]: r for r in self.study["rows"] if r.get("ids") == ["B10", "B27"]}
        self.assertEqual(set(rows), {"original", "displayed", "supplement"})
        for kind in ["text", "code"]:
            for side in ["forward", "reverse"]:
                field = kind + "_" + side
                self.assertEqual(rows["displayed"][field], "same")
                self.assertEqual(rows["supplement"][field], "partial")
                self.assertEqual(rows["original"][field], "partial")

    def test_strict_replay_retains_four_and_substitutes_one(self):
        judged = self.study["corroborations"]["rows"]
        self.assertEqual(Counter(r["verdict"] for r in judged), {"same": 5, "partial": 3})
        known = {(r["case"], *r["ids"]): r["verdict"] for r in judged}
        novel = {(r["case"], *r["ids"]): r["verdict"] for r in self.study["alternatives"]["rows"]}
        self.assertEqual(novel, {("review-053", "A7", "B27"): "same"})
        self.assertEqual(len(self.study["policy"]), 12)
        for variant in ("strict", "audit"):
            for case in ("review-053", "review-106"):
                records = [r for r in self.study["policy"] if r["case"] == case and r["variant"] == variant]
                self.assertEqual(len(records), 2)
                for run in records:
                    accepted = {(case, *ids) for ids in run["pairs"]}
                    if case == "review-053":
                        self.assertEqual(accepted - known.keys(), set(novel))
                    self.assertEqual([known[k] for k in accepted & known.keys()], ["same", "same"])

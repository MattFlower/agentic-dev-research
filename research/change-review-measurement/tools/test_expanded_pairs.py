"""Offline synthetic contract checks. No provider or private data required."""
import json
from unittest import TestCase

from assignment_screen import classify, job, parse
from expanded_pairs import candidate_votes, normalized, prompt_for, summarize, VERIFY


class ExpandedTests(TestCase):
    def test_missing_batch_is_not_a_negative(self):
        positive = {"F1": dict(verdict="additional", quoteVerified=True)}
        missing = {"F1": dict(verdict="additional", quoteVerified=False)}
        self.assertIsNone(candidate_votes(["F1"], [positive, None]))
        self.assertIsNone(candidate_votes(["F1"], [positive]))
        self.assertEqual(candidate_votes(["F1"], [positive, missing]), {"F1": 1})
        self.assertEqual(candidate_votes(["F1"], [positive, positive]), {"F1": 2})
        self.assertEqual(candidate_votes([], [positive, positive]), {})

    def test_missing_reviews_remain_in_denominator(self):
        zero = dict(accepted=0, visible=0, eligible=0, pending=1, remapped=0)
        one = dict(zero, accepted=1, visible=1, eligible=1)
        result = summarize([dict(zero, status="empty"), dict(one, status="complete", both=1),
                            dict(one, status="incomplete"), dict(one, status="missing_source"),
                            dict(status="incomplete_review")])
        self.assertEqual(result["requests"], 5)
        self.assertEqual(result["measured_requests"], 2)
        self.assertEqual(result["eligible"], 3)
        self.assertEqual(result["measured_eligible"], 1)
        self.assertEqual(result["flagged_requests"], 1)

    def test_single_fence_only_and_no_duplicate_keys(self):
        self.assertEqual(normalized('```json\n{"answers":[]}\n```'), {"answers": []})
        for text in ('{"answers":[],"answers":[]}', '{"answers":[{"key":"K1","key":"K2"}]}',
                     '{"answers":[],"extra":true}', '{"answers":{}}', '[]', '{"answers":[]} done'):
            with self.assertRaises(ValueError):
                normalized(text)

    def test_native_job_has_exact_data_and_order(self):
        item = dict(lead=dict(file="a"), other=dict(file="b"))
        block = dict(request="r", items={"F3": item, "F1": item}, sources=dict(a="x", b="y"), controls={})
        data = dict(request="r", items=dict(K1=item, K2=item), sources=block["sources"])
        native = dict(prompt=VERIFY + json.dumps(data), payload=data, mapping=dict(K1="F3", K2="F1"))
        self.assertEqual(prompt_for(native, block, ["F3", "F1"]), native["prompt"])
        with self.assertRaises(ValueError):
            prompt_for(native, block, ["F1", "F3"])
        with self.assertRaises(ValueError):
            prompt_for(dict(native, prompt=native["prompt"].replace('"x"', '"z"')), block, ["F3", "F1"])


class AssignmentTests(TestCase):
    def setUp(self):
        self.report = dict(request="request", findings=[
            dict(id=f"F{i}", title="t", failureScenario="s", line=i, tier=tier, file="a")
            for i, tier in enumerate(("fix", "ask", "fix", "withheld", "follow_up"), 1)])

    def test_reverse_preserves_report_identity_and_proposal_order(self):
        forward, reverse = [job(self.report, "F1", ["test1", "test2"], flip) for flip in (False, True)]
        self.assertEqual(set(forward["mapping"]), {"A1", "A2", "A3"})
        self.assertEqual(reverse["mapping"]["A1"]["id"], "F3")
        self.assertIn('"target": "A3"', reverse["prompt"])
        self.assertIn('"tests": ["test2", "test1"]', reverse["prompt"])
        pending = dict(status="pending", match="A2")
        overlap = dict(status="covered", match="A1")
        raw = json.dumps(dict(agreement="same", first=pending, second=overlap))
        result = parse(raw, reverse)
        self.assertEqual(result, ("same", [("covered", "F3"), ("pending", "F2")]))
        self.assertEqual(classify([result, result], "F1"), "pending")
        for bad in (dict(status="covered", match="A2"), dict(status="pending", match=""),
                    dict(status="uncertain", match="A1"), dict(status="covered", match="F3")):
            with self.assertRaises(ValueError):
                parse(json.dumps(dict(agreement="same", first=bad, second=overlap)), forward)

    def test_only_stable_novel_tests_reach_inspection(self):
        other = ("same", [("covered", "F3")] * 2)
        new = ("same", [("distinct", "")] * 2)
        self.assertEqual(classify([other, other], "F1"), "other_fix")
        self.assertEqual(classify([new, other], "F1"), "uncertain")
        self.assertEqual(classify([new, None], "F1"), "incomplete")
        self.assertEqual(classify([new, ("different", new[1])], "F1"), "unstable_test")
        self.assertEqual(classify([new, new], "F1"), "inspect")


class SupplementTests(TestCase):
    def test_missing_regular_blob_only_with_exact_tree(self):
        from pathlib import Path
        import subprocess
        from tempfile import TemporaryDirectory
        from recover_pair_sources import recovered_root

        with TemporaryDirectory() as folder:
            root = Path(folder)
            repo = root / "repo"
            def git(*args):
                return subprocess.check_output(["git", "-C", repo, *args], text=True).strip()
            repo.mkdir()
            git("init", "-q")
            (repo / "src").mkdir()
            (repo / "src/file").write_text("saved text")
            (repo / "src/link").symlink_to("file")
            git("add", "src")
            tree = git("write-tree")
            (repo / "evals").mkdir()
            (repo / "evals/unused").write_text("unrelated")
            git("add", "evals")
            git("-c", "user.name=test", "-c", "user.email=test@example.invalid", "commit", "-qm", "fixture")
            case = dict(id="review-044", split="dev", head=git("rev-parse", "HEAD"), input=dict(prompt="test"))
            (repo / "src/file").write_text("current text")
            for p in ("reports", "captures", "data/change-reviews"):
                (root / p).mkdir(parents=True)
            report = dict(id="cr-abc", request="test", reviewedTree=tree, base="a", head="b")
            report_file = root / "reports/review-044.1.json"
            report_file.write_text(json.dumps(report))
            (root / "captures/review-044.1.json").write_text(json.dumps(
                dict(reportId="cr-abc", caseId="review-044", split="dev")))
            path = "data/change-reviews/cr-abc.snapshot.json"
            original = json.dumps(dict(files={}, reviewId="cr-abc", base="a", head="b"))
            (root / path).write_text(original)
            def recover(name):
                return recovered_root(repo, case, root, root, {name}, ("src/",))
            for invalid in ("src/link", "src/../file", "evals/unused", "src/missing"):
                with self.assertRaises(ValueError):
                    recover(invalid)
            dest = recover("src/file")
            self.assertEqual(json.loads((dest / path).read_text())["files"],
                             {"src/file": {"content": "saved text", "truncated": False}})
            self.assertEqual((root / path).read_text(), original)
            report_file.write_text(json.dumps(dict(report, reviewedTree="other")))
            with self.assertRaisesRegex(ValueError, "reviewed tree"):
                recover("src/file")


class ScorecardTests(TestCase):
    """Cross-check the published aggregates without opening any private inputs."""

    def load(self, name):
        from pathlib import Path
        return json.loads((Path(__file__).resolve().parents[1] / (name + ".json")).read_text())

    def test_visible_pairs_and_recovered_subset_balance(self):
        primary = self.load("expanded-pairs")
        supplement = self.load("expanded-supplement")
        missing = [r for r in primary["reviews"] if r["status"] == "missing_source"]
        for k in ("eligible", "visible", "accepted", "pending", "remapped"):
            self.assertEqual(sum(r[k] for r in missing), supplement["totals"][k])
        for scores, name in ((primary, "expanded-screen"), (supplement, "expanded-supplement-screen")):
            self.assertEqual(scores["totals"], summarize(scores["reviews"]))
            self.assertEqual(scores["totals"]["flagged_both"], len(self.load(name)["results"]))
            calls = 0
            for r in scores["reviews"]:
                for order in r.get("orders", []):
                    calls += 1
                    if order["status"] == "accepted":
                        self.assertEqual(sum(order["verdicts"].values()), r["visible"])
            self.assertEqual(scores["verifier"]["calls"], calls)

    def test_extra_guard_reuses_edits_and_does_not_change_other_scores(self):
        initial = self.load("assignment-wait")
        later = self.load("assignment-preference")
        self.assertEqual(initial["usage"], later["usage"])
        self.assertEqual(initial["tests"] + 1, later["tests"])
        self.assertEqual(initial["results"].keys(), later["results"].keys())
        for key, row in initial["results"].items():
            updated = later["results"][key]
            self.assertEqual(updated, dict(row, preference=updated["preference"],
                                           complete=row["complete"] and updated["preference"]))

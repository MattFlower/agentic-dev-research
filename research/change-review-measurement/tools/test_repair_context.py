"""Synthetic contract tests for the context comparison."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from repair_context import ARMS, IDS, jobs, saved_cases, titles


class ContextTests(TestCase):
    def test_saved_selection_requires_exact_dev_cases(self):
        cases = [dict(id="review-" + n, head="a" * 40, snapshot=True, split="dev", repo="MattFlower/limitless")
                 for n in IDS]
        with TemporaryDirectory() as d:
            def read(rows):
                (Path(d) / "cases.json").write_text(json.dumps(dict(cases=rows)))
                return saved_cases(Path(d))
            self.assertEqual(read(cases), cases)
            for changed in (cases[:-1], cases[::-1], cases + [cases[0]],
                            [dict(cases[0], split="other"), *cases[1:]]):
                with self.assertRaises(ValueError):
                    read(changed)

    def test_extract_only_names_in_group(self):
        raw = 'describe("routing bounded slot waits", () => {\n'
        for i in range(15):
            raw += f'  test.each(["start", "end"] as const)(\n    "case {i} %s", fn);\n'
        raw += '  test.each([0, 2, 10])("take %ss", fn);\n});\ndescribe("audit allowances", fn);'
        self.assertEqual(titles(raw)[-3:], ["take 0s", "take 2s", "take 10s"])
        self.assertEqual(titles(raw, printed=True)[-3:], ["take %ss"] * 3)
        for changed in (raw.replace("end", "start"), raw.replace("take %s", "take ")):
            with self.assertRaises(ValueError):
                titles(changed)

    def test_only_intervention_changes_in_each_block(self):
        original = []
        for key in ("wait0", "wait1"):
            for repeat in ("1", "2"):
                for label in ("lead", "test"):
                    extra = {} if label == "lead" else dict(additionalCheck=key)
                    data = dict(request="example", reviewContext=extra, source="source")
                    original.append((key, label + repeat, dict(prompt="plain " + json.dumps(data))))
        plan = jobs(original, ["first", "last"])
        self.assertEqual(len(plan), 16)
        for i in range(0, 16, 4):
            block = plan[i:i+4]
            self.assertEqual(len({(key, arm[-1]) for key, arm, _ in block}), 1)
            self.assertEqual(set(arm[:-1] for _, arm, _ in block), set(ARMS))
            for key, arm, job in block:
                extra = {}
                if arm[:-1] in ("test", "both"):
                    extra["additionalCheck"] = key
                if arm[:-1] in ("names", "both"):
                    extra["existingTestNames"] = ["first", "last"]
                data = dict(request="example", reviewContext=extra, source="source")
                self.assertEqual(job["prompt"], "plain " + json.dumps(data))


class CaptureTests(TestCase):
    def test_require_exact_bytes_and_no_other_changes(self):
        from capture_audit import check_files

        original = dict(head="a", files={"old": dict(content="old", truncated=False)})
        additions = {"new": dict(content="exact", truncated=False)}
        expected = dict(head="a", files={**original["files"], **additions})
        check_files(original, expected, {"new": "exact"})
        check_files(original, original, {})
        for changed in (original, dict(expected, head="b"), dict(expected, files=additions),
                        dict(expected, files={**expected["files"], "extra": {}}),
                        dict(expected, files=dict(expected["files"], new=dict(content="exact", truncated=True))),
                        dict(expected, files=dict(expected["files"], new=dict(content="live", truncated=False)))):
            with self.assertRaises(ValueError):
                check_files(original, changed, {"new": "exact"})

    def test_rebuilt_tree_omits_evals_and_ignores_current_files(self):
        import subprocess
        from capture_audit import reviewed_repo

        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "origin"
            repo.mkdir()
            def git(*args, folder=repo):
                return subprocess.check_output(["git", "-C", folder, *args], text=True).strip()
            git("init", "-q")
            (repo / "file").write_text("reviewed")
            git("add", "file")
            tree = git("write-tree")
            (repo / "evals").mkdir()
            (repo / "evals/unused").write_text("fixture")
            git("add", "evals")
            git("-c", "user.name=test", "-c", "user.email=test@example.invalid", "commit", "-qm", "input")
            head = git("rev-parse", "HEAD")
            (repo / "file").write_text("unreviewed")
            reviewed_repo(repo, root / "rebuilt", head, tree)
            self.assertEqual(git("show", tree + ":file", folder=root / "rebuilt"), "reviewed")
            self.assertEqual(git("ls-files", folder=root / "rebuilt"), "file")
            with self.assertRaisesRegex(ValueError, "Different reviewed tree"):
                reviewed_repo(repo, root / "wrong", head, git("rev-parse", "HEAD^{tree}"))


class ResultsTests(TestCase):
    def test_cost_and_scores_reconcile_with_the_same_proposals(self):
        root = Path(__file__).resolve().parents[1]
        before, after = [json.loads((root / f"repair-context-{tag}.json").read_text())
                         for tag in ("names", "transfer")]
        self.assertEqual(before["usage"], after["usage"])
        self.assertEqual(set(before["results"]), set(after["results"]))
        self.assertEqual(after["tests"], before["tests"] + 2)
        for key, row in before["results"].items():
            update = after["results"][key]
            self.assertEqual(update, dict(row, inactive=update["inactive"], sequence=update["sequence"],
                                          complete=row["complete"] and update["inactive"] and update["sequence"]))
        for result in (before, after):
            self.assertEqual(set(result["arms"]), set(ARMS))
            for name, summary in result["arms"].items():
                rows = [r for k, r in result["results"].items() if k.split("-")[1][:-1] == name]
                self.assertEqual(summary["usage"]["calls"], len(rows))
                self.assertEqual(summary["complete"], sum(r["complete"] for r in rows))
                self.assertEqual(summary["existing_pass"], sum(not r["existing_failures"] for r in rows))
                self.assertEqual(summary["unique_tested"], len({r["variant"] for r in rows}))
            total = sum(a["usage"]["estimated_usd"] for a in result["arms"].values())
            self.assertAlmostEqual(total, result["usage"]["estimated_usd"], delta=.0003)


class RetrievalTests(TestCase):
    def test_nearest_changed_filename(self):
        from group_retrieval import closest
        files = {"test/unit.test.ts", "test/module.test.ts"}
        self.assertEqual(closest("src/module/unit.ts", files), "test/unit.test.ts")
        self.assertEqual(closest("src/module/other.ts", files), "test/module.test.ts")
        self.assertIsNone(closest("src/other.ts", files))
        self.assertIsNone(closest("misc/unit.ts", files))

    def test_groups_require_positive_unique_overlap(self):
        from group_retrieval import busiest
        source = 'describe("a", () => {\n  test();\n});\ndescribe("b", () => {\n  test();\n});'
        first = "@@ -1 +2 @@\n"
        self.assertEqual(busiest(source, first), ("selected", 1))
        self.assertEqual(busiest(source, first + "@@ -3 +4,2 @@\n"), ("selected", 4))
        self.assertEqual(busiest(source, first + "@@ -3 +4,1 @@\n"), ("tie", None))
        self.assertEqual(busiest(source, "@@ -1 +2,0 @@\n"), ("no_group", None))

    def test_replay_recovers_only_the_missing_case(self):
        root = Path(__file__).resolve().parents[1]
        def read(name):
            return json.loads((root / (name + ".json")).read_text())
        from expanded_pairs import summarize
        primary = read("expanded-pairs")
        extra = read("expanded-supplement")
        before, after = read("capture-before"), read("capture-after")
        self.assertEqual(primary["totals"], before["totals"])
        complete = [r for r in primary["reviews"] if r["status"] != "missing_source"]
        self.assertEqual(after["totals"], summarize(complete + extra["reviews"]))
        self.assertEqual(after["saved_replies"], before["saved_replies"] + extra["verifier"]["calls"])
        self.assertEqual(after["unchanged_inputs"], before["unchanged_inputs"])
        self.assertEqual(after["originally_missing_files"], 1)
        self.assertEqual(after["totals"]["measured_eligible"], read("group-retrieval")["eligible"])

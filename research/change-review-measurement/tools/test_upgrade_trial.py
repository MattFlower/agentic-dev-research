"""No private data, CLI credentials or model calls required."""
from pathlib import Path
import json
import unittest

from selected_tests import features, placebo, rank, select, words
from selection_audit import coverage, matches
from upgrade_trial import ARMS, TASKS
from assertion_trial import ARMS as BODY_ARMS, excerpts
from upgrade_checks import CHECKS


def item(title, *, file="test/other.test.ts", imports=(), each=False):
    return dict(title=title, path=file, imports=imports, body="test " + title, groups=[], each=each)


class SelectorTests(unittest.TestCase):
    def test_query_ignores_other_context(self):
        lead = dict(title="Failure in VersionIndex", failureScenario="alpha", other="unrelated")
        prepared = features([item("Version index reads the wrong value"), item("Unrelated thing returns zero")])
        self.assertEqual(words("VersionIndex"), {"version", "index"})
        first = rank(prepared, "src/x.ts", [lead], set())
        second = rank(prepared, "src/x.ts", [dict(lead, other="version")], set())
        self.assertEqual(first, second)
        self.assertEqual(len(select(first)), 1)
        self.assertIn("Version", first[0][1]["title"])

    def test_import_and_change_are_distinct(self):
        direct = item("A test of some object", imports=["../src/x.ts"])
        changed = item("A different object", file="test/y.test.ts")
        order = rank(features([changed, direct]), "src/x.ts", [], {changed["path"]})
        self.assertEqual(order, [(10, direct), (3, changed)])

    def test_low_ranked_names_exclude_other_files_and_duplicates(self):
        ranked = [(100-i, item("fixture name %02d" % i, file=f"test/{i//5}.test.ts")) for i in range(50)]
        chosen = select(ranked)
        self.assertEqual(len(chosen), 8)
        self.assertEqual(sum(r["path"] == chosen[0]["path"] for r in chosen), 3)
        neutral = placebo(ranked, chosen)
        self.assertEqual(len(set(neutral)), 8)
        self.assertEqual(list(map(len, neutral)), [len(r["title"]) for r in chosen])
        self.assertFalse(set(neutral).intersection(r["title"] for r in chosen))

    def test_template_requires_matching_source(self):
        row = item("allows %s.%s of %j", each=True)
        name = 'allows opt.alias of ["v"]'
        self.assertTrue(matches(row, name))
        self.assertFalse(matches(dict(row, each=False), name))
        self.assertFalse(matches(row, name.replace(".", "-")))
        self.assertEqual(coverage([(8, row)], "test/other.test.ts", [name])["names"], 1)
        self.assertEqual(coverage([(8, row)], "test/b.test.ts", [name])["names"], 0)

    def test_same_name_is_not_evidence_of_failure_in_another_file(self):
        r = item("some test title")
        self.assertEqual(coverage([(8, r)], "test/b.test.ts", [r["title"]])["file"], 0)

    def test_excerpt_control_must_match_length_and_exclude_selected_files(self):
        ranked = [(100-i, item(f"test number {i:02}", file=f"test/{i}.test.ts")) for i in range(16)]
        ranked[12][1]["path"] = ranked[0][1]["path"]
        best, other = excerpts(ranked)
        self.assertEqual(best, ranked[0][1])
        self.assertNotEqual(other["path"], best["path"])
        for _, row in ranked[13:]:
            row["body"] += " long"
        with self.assertRaises(ValueError):
            excerpts(ranked)


class Scorecards(unittest.TestCase):
    def test_totals_and_rechecks(self):
        root = Path(__file__).resolve().parents[1]
        def read(name):
            return json.loads((root / (name + ".json")).read_text())
        followup = read("upgrade-recheck")
        standalone = read("upgrade-standalone")
        for study, arms in (("upgrade", ARMS), ("assertion", BODY_ARMS)):
            data = read(study + "-results")
            self.assertEqual(set(TASKS), set(data))
            self.assertEqual(read(study + "-plan")["count"], len(data) * len(arms) * 4)
            for task, block in data.items():
                _, count, primary, guards = CHECKS[task]
                self.assertEqual(block["tests"], count + len(primary | guards))
                rows = block["results"]
                self.assertEqual(set(rows), {a + str(i) for a in arms for i in range(1, 5)})
                extra = followup[study][task]
                self.assertEqual(set(extra["additional_failures"]), {k for k, v in rows.items() if v.get("complete")})
                observed = standalone[study][task]
                self.assertEqual(observed["baseline_failures"], 0)
                self.assertEqual(observed["tests"], count)
                self.assertEqual(observed["failures"], {k: r["existing_failures"] for k, r in rows.items()
                                                       if r["status"] == "tested"})
                self.assertEqual(sum(extra["failure_lines"].values()), sum(observed["failures"].values()))
                variants = {}
                for row in rows.values():
                    if "variant" in row:
                        self.assertEqual(variants.setdefault(row["variant"], row), row)
                    if row["status"] == "tested":
                        missed = set(row["missed"])
                        self.assertTrue(missed <= primary | guards)
                        self.assertEqual(row["assigned"], not (primary & missed))
                        self.assertEqual(row["guards"], not (guards & missed))
                        self.assertLessEqual(row["selected_failures"], row["existing_failures"])
                        self.assertEqual(row["complete"], not missed and not row["existing_failures"])
                self.assertEqual(len(variants), block["variants"])
                self.assertEqual(set(block["arms"]), set(arms))
                for arm, summary in block["arms"].items():
                    group = [rows[arm + str(i)] for i in range(1, 5)]
                    tests = [r for r in group if r["status"] == "tested"]
                    self.assertEqual(summary["attempts"], 4)
                    self.assertEqual(summary["usage"]["calls"], 4)
                    self.assertEqual(summary["compiled"], len(tests))
                    self.assertEqual(summary["primary"], sum(r["assigned"] for r in tests))
                    self.assertEqual(summary["guard_failures"], sum(not r["guards"] for r in tests))
                    self.assertEqual(summary["existing_failures"], sum(bool(r["existing_failures"]) for r in tests))
                    self.assertEqual(summary["complete"], sum(r["complete"] for r in tests))

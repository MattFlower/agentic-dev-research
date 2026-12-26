from copy import deepcopy
from unittest import TestCase

from capture_pairing import instrument, MARK
from corrected_ranking import check_run, cohort, top, matrix
from pairing_after_check import (BASE, DATA, PILOT, archived, fresh_candidates,
                                 fresh_prompts, load, split_prompt)
from prepare_judging import harm_packets


class CoverageTests(TestCase):
    def test_preselected_cohort_reproduces_the_restored_set(self):
        expected, shared = cohort()
        jobs, keys = harm_packets()
        self.assertEqual(sum(map(len, expected.values())), 80)
        self.assertEqual(len(shared), 35)
        self.assertEqual(len(expected), 17)
        for case, ids in expected.items():
            self.assertCountEqual(ids, keys[case].values())
            for item in jobs[case].values():
                self.assertEqual(set(item), {"title", "line", "file", "failureScenario", "evidence"})

    def test_no_shared_omissions_or_remapped_reconstructed_ids(self):
        saved = dict(report="test.1", case="test", stage="harm", mode="reconstructed",
                     expected_ids=["F1", "F2"], placed={"F1": "limited", "F2": "serious"},
                     runs=[dict(asked=["F1", "F2"])])
        def check(run):
            return check_run(run, "test", "reconstructed", ["F1", "F2"])
        self.assertEqual(check(saved), [[("F1", "F1"), ("F2", "F2")]])
        for patch in (dict(asked=["F1"]), dict(asked=["F2", "F1"]), dict(asked=["F1", "F1"]),
                      dict(asked=["F3", "F4"], findingIds=["F1", "F2"]), dict(error="failure")):
            run = deepcopy(saved)
            run["runs"][0].update(patch)
            with self.assertRaises(ValueError):
                check(run)
        run = dict(saved, mode="exact", runs=[dict(asked=["F8", "F9"], findingIds=["F1", "F2"])])
        self.assertEqual(check_run(run, "test", "exact", ["F1", "F2"]), [[("F8", "F1"), ("F9", "F2")]])

    def test_priorities_do_not_remove_split_votes_from_the_queue(self):
        truth = {"f": "limited", "g": "disputed", "h": "serious"}
        ratings = {"f": "limited", "g": "serious", "h": "serious"}
        order = {"one": ["f", "g", "h"]}
        self.assertEqual(top(ratings, order, truth, 1), 0)
        self.assertEqual(top(ratings, order, truth, 2), 1)
        self.assertEqual(matrix(ratings, truth, truth)["disputed as serious"], 1)


class PairingTests(TestCase):
    def test_trial_changes_only_the_prompt_in_a_copy(self):
        self.assertIn("PAIRING_CAPTURE", instrument(MARK))
        with self.assertRaises(ValueError):
            instrument(instrument(MARK))
        capture = dict(mode="model", rows=[[{"focused": False}], [{"focused": True}]],
                       prompt=BASE + '# Reviewer A\nSame text\nReply with one JSON object\n'
                              '{ "pairs": [ { "a": "A1", "b": "B2" } ] }')
        prompts = fresh_prompts(capture)
        self.assertEqual(prompts["base"], capture["prompt"])
        self.assertIn("Same text", prompts["extended"])
        self.assertIn('"overlaps"', prompts["extended"])

    def test_skip_when_only_one_role_survives(self):
        rows = [("F1", True, dict(title="x", file="a", line=3, failureScenario="test"))]
        self.assertIsNone(split_prompt(rows)[0])
        rows.append(("F3", False, rows[0][2]))
        text, groups = split_prompt(rows)
        self.assertEqual(groups, {"G": {"G1": "F3"}, "X": {"X1": "F1"}})
        self.assertNotIn("F3", text)

    def test_nearby_nonlinks_are_included_for_judging(self):
        rows = {"B1": dict(file="a", line=2, focused=False),
                "B2": dict(file="a", line=5, focused=True),
                "B3": dict(file="b", line=2, focused=True)}
        self.assertEqual(fresh_candidates(dict(extended=[], post=[]), rows), [("B1", "B2")])

    def test_committed_trial_has_no_withheld_surface(self):
        study = load(DATA.parent / "pairing-after-check.json")
        self.assertEqual(len(list(archived())), 50)
        self.assertEqual(set(study["fresh"]["trials"]), set(PILOT))
        for row in study["archive"]["entries"]:
            self.assertNotIn("withheld", row["tiers"])
        for trial in study["fresh"]["trials"].values():
            for run in trial["post"]:
                self.assertTrue(all(key in trial["visible"] for edge in run["pairs"] for key in edge))

    def test_repeated_text_filter_keeps_a_known_partial_match(self):
        data = load(DATA.parent / "repair-filter.json")
        archive = load(DATA.parent / "pairing-after-check.json")["archive"]["entries"]
        expected = {(r["case"], r["arm"], tuple(r["ids"])) for r in archive}
        rows = [r for r in data["rows"] if r["arm"] != "fresh"]
        self.assertCountEqual([(r["case"], r["arm"], tuple(r["ids"])) for r in rows], expected)
        self.assertEqual(len(rows), 111)
        self.assertEqual(sum((r["forward"] == "same") != (r["reverse"] == "same")
                             for r in rows), 24)
        retained = [r for r in data["rows"] if r["arm"] == "fresh" and
                    r["forward"] == r["reverse"] == "same" and r["verdict"] == "partial"]
        self.assertEqual([(r["case"], r["ids"]) for r in retained], [("review-053", ["B10", "B27"])])


class RankingResultsTests(TestCase):
    def test_reconstructed_ratings_cover_both_groups_once(self):
        from decision_study import consensus
        result = load(DATA.parent / "corrected-ranking.json")["reconstructed"]
        expected, shared = cohort()
        order = {c: [c + "/" + i for i in ids] for c, ids in expected.items()}
        keys = [k for ids in order.values() for k in ids]
        self.assertCountEqual(keys, result["blind"])
        self.assertCountEqual(shared, result["groups"]["shared"])
        self.assertCountEqual(set(keys) - shared, result["groups"]["restored"])
        truth = {k: consensus(row) for k, row in result["blind"].items()}
        self.assertEqual(len(result["runs"]), 5)
        changed = result["top3_changes"]
        self.assertEqual(len({k.split("/")[0] for k in changed}), 4)
        self.assertEqual(sum(truth[k] == "disputed" for k in changed), 9)
        self.assertFalse(any(truth[k] == "serious" for k in changed))
        for run in result["runs"].values():
            self.assertCountEqual(run["ratings"], keys)
            self.assertEqual(run["top3"], top(run["ratings"], order, truth))
            for name, members in result["groups"].items():
                self.assertEqual(run["by_group"][name], matrix(run["ratings"], truth, members))

    def test_exact_includes_all_renumbered_inputs(self):
        result = load(DATA.parent / "corrected-ranking.json")["exact"]
        ids = [c + "/" + fid for c, batches in result["batches"].items()
               for batch in batches for key, fid in batch if key != fid]
        self.assertEqual(len(ids), 17)
        self.assertCountEqual(ids, result["original"])
        self.assertEqual(len(result["runs"]), 3)
        for run in result["runs"].values():
            self.assertEqual(run["ratings"], result["original"])

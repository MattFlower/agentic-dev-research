from collections import Counter
from unittest import TestCase

from claim_audit import DATA, load
from decision_study import (consensus, differences, preview_finding, reference_preview, standalone_reason,
                            summarize, validate)
from prepare_judging import joint_packets, repair_packets


class DecisionTests(TestCase):
    def test_validate_requires_complete_unique_answers(self):
        ok = {"key": "P1", "verdict": "same", "why": "The same edit covers both"}
        for invalid in ([], [ok, ok], [dict(ok, key="P2")], [dict(ok, why=" ")],
                        [dict(ok, verdict="other")]):
            with self.assertRaises(ValueError):
                validate(invalid, {"P1"}, {"same"})
        with self.assertRaises(ValueError):
            validate([ok], {"P1"}, {"same"}, intent=True)
        self.assertEqual(validate([ok], {"P1"}, {"same"}), {"P1": ok})

    def test_joint_inputs_retain_pairs_but_hide_prior_decisions(self):
        jobs, mapping = joint_packets()
        _, pairs = repair_packets()
        self.assertEqual(sum(map(len, jobs.values())), 32)
        for case, entries in jobs.items():
            for key, packet in entries.items():
                self.assertEqual(mapping[case][key], pairs[case][key])
                self.assertEqual(set(packet), {"claims", "citations"})
                for claim in packet["claims"]:
                    self.assertEqual(set(claim), {"file", "line", "title", "failureScenario", "evidence"})

    def test_saved_decisions_reproduce_summary_and_blind_keys(self):
        _, pairs = repair_packets()
        study = load(DATA.parent / "repair-decisions.json")
        self.assertEqual(summarize(study["rows"]), study["summary"])
        expected = {(case, key) for case, m in pairs.items() for key in m}
        self.assertEqual(len(expected), len(study["rows"]))
        self.assertEqual(expected, {(r["case"], r["key"]) for r in study["rows"]})
        for r in study["rows"]:
            self.assertEqual(pairs[r["case"]][r["key"]], [r["arm"], r["left"], r["right"]])
            self.assertEqual("claude_joint" in r, r["group"] == "exact")
        exact = study["summary"]["exact"]
        self.assertEqual((exact["pairs"], exact["same"], exact["twice_same"]), (32, 8, 7))
        self.assertEqual(exact["joint_same_disputed"], 2)
        self.assertEqual(exact["title_distinct"], 1)

    def test_disagreement_is_not_counted_as_support(self):
        data = load(DATA.parent / "intent-support.json")
        self.assertEqual(summarize(data["rows"]), data["summary"])
        actions = Counter(consensus(r, "_action") for r in data["rows"])
        self.assertEqual(actions, dict(fix=5, ask=4, leave=3, disputed=33))
        self.assertEqual(sum(r["group"].startswith("missing") for r in data["rows"]), 15)

    def test_reference_preview_survives_sort_and_carry(self):
        old = dict(id="F2", title="Lost event", tier="ask", check=dict(
            harm="serious", harmWhy="Same effect as F1. The summary loses an event."))
        after_sort = dict(old, id="F1")
        carried = dict(after_sort, id="F13", carried={"id": "F1", "rounds": 1})
        for f in (old, after_sort, carried):
            preview = preview_finding(f)
            self.assertEqual(preview["check"]["harmWhy"], "")
            self.assertEqual(dict(preview, check=f["check"]), f)
            self.assertEqual(preview["check"]["harm"], "serious")
            self.assertIn("F1", f["check"]["harmWhy"])
            self.assertEqual(preview_finding(preview), preview)
        keep = dict(old, check=dict(harm="limited", harmWhy="The counter lags."))
        self.assertEqual(preview_finding(keep), keep)
        self.assertIsNone(standalone_reason("See f18 and F22"))
        self.assertEqual(standalone_reason("The file UTF16 is missing"), "The file UTF16 is missing")
        preview = reference_preview()
        self.assertEqual(preview["ask"]["omitted"], 36)
        self.assertEqual(preview["follow_up"]["omitted"], 14)

    def test_ranking_uses_the_same_findings_in_each_comparison(self):
        data = load(DATA.parent / "ranking-replay.json")
        self.assertEqual(data["historical"], reference_preview())
        for cohort, size in (("stock", 43), ("full", 64)):
            runs = data[cohort]
            self.assertEqual(data["differences"][cohort], differences(runs))
            for name, run in runs.items():
                self.assertEqual(len(run["ratings"]), size)
                self.assertTrue(set(run["references"]) <= run["ratings"].keys())
                if name.startswith("standalone"):
                    self.assertFalse(run["references"])
        self.assertEqual(sum(len(r["references"]) for r in data["full"].values()), 8)
        self.assertLess(data["stock"]["base1"]["ratings"].keys(),
                        data["full"]["base1"]["ratings"].keys())
        with self.assertRaises(ValueError):
            differences(dict(data["stock"], base1=data["full"]["base1"]))

from collections import Counter
from unittest import TestCase
from unittest.mock import patch

from claim_audit import DATA, load
from pairing_trial import count_required, inputs, links, summarize
from tier_conflicts import reports


class PairingTests(TestCase):
    def test_corroboration_and_overlap_use_separate_slots(self):
        cross, errors = links([dict(a="A1", b="B1")], ("a", "b"), {"A1"}, {"B1", "B2"})
        within, bad = links([dict(general="B1", focused="B2")], ("general", "focused"),
                            {"B1"}, {"B2"})
        self.assertEqual(cross, [("A1", "B1")])
        self.assertEqual(within, [("B1", "B2")])
        self.assertEqual((errors, bad), (0, 0))

    def test_reject_wrong_side_out_of_range_and_all_ambiguous_partners(self):
        rows = [dict(g=g, f=f) for g, f in [("A1", "B1"), ("B1", "B2"), ("B2", "B4"),
                                          ("B1", "B3"), ("B1", "B5"), ("B4", "B6")]]
        rows.extend([None, {"g": "B2", "f": []}])
        pairs, rejected = links(rows, ("g", "f"), {"B1", "B2"}, {"B3", "B4", "B5"})
        self.assertEqual((pairs, rejected), ([("B2", "B4")], 7))
        self.assertEqual(links([rows[2], rows[2]], ("g", "f"), {"B2"}, {"B4"}), ([], 2))

    def test_static_deletion_transfers_no_labels(self):
        fs = [dict(id="F1", tier="fix"), dict(id="F2", tier="ask"),
              dict(id="F3", tier="withheld"), dict(id="F4", tier="ask")]
        indices = dict(F1=0, F2=0, F3=1, F4=1)
        self.assertEqual(count_required(fs, indices, set()), {"fix": 1, "shown": 2})
        self.assertEqual(count_required(fs, indices, {"F1", "F4"}), {"fix": 0, "shown": 1})

    def test_trial_inputs_preserve_finding_counts_and_hide_tiers(self):
        runs = list(inputs())
        self.assertEqual(len(runs), 50)
        self.assertEqual(sum(len(row[2]) for row in runs), 1640)
        for arm, case, mapping, focused, codex, prompts in runs:
            self.assertTrue(all(k in mapping and k.startswith(codex) for k in focused))
            self.assertTrue(all(n in (1, 2) for n in Counter(mapping.values()).values()))
            sections = [p.split("# Reviewer A", 1)[1].rsplit("Reply with one JSON", 1)[0]
                        for p in prompts.values()]
            self.assertEqual(*sections)
            self.assertNotIn('"overlaps":', prompts["base"])
            self.assertIn('"overlaps":', prompts["extended"])
        # Source text can itself quote a JSON field called "tier".
        changed = ((arm, case, [dict(f, tier="redacted", check=None) for f in fs])
                   for arm, case, fs in reports())
        with patch("pairing_trial.reports", return_value=changed):
            self.assertTrue(runs == list(inputs()))

    def test_archived_comparison(self):
        data = load(DATA.parent / "pairing-trial.json")
        results = data["reports"]
        self.assertEqual(summarize(results), data["summary"])
        self.assertEqual(len(results), 50)
        self.assertEqual(sum(len(r["controls"]) for r in results), 97)
        self.assertEqual(sum(len(r["overlaps"]) for r in results), 168)
        self.assertEqual(sum("claude" in e for r in results for e in r["overlaps"]), 124)
        self.assertNotIn("unjudged", data["summary"]["overlaps"])
        self.assertEqual(data["summary"]["groups"]["exact"]["linked"], {"same": 7})
        self.assertEqual(data["stress"]["required"]["drop_focused"]["shown"], 37)

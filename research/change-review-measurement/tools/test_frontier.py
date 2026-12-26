"""Public regression tests. No private cases, network access or provider calls."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from frontier_pairing import cohort, remap, targeted
from frontier_results import decode, indices, selections, tally
from frontier_screen import HERE, orders


class FrontierTests(TestCase):
    def test_non_dev_rejected_before_capture_read(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "dev.json").write_text(json.dumps({"cases": [{"split": "not-dev"}]}))
            with self.assertRaisesRegex(ValueError, "dev"):
                cohort(root, root)

    def test_swap_only_competing_b_slots(self):
        def row(i, focused=False):
            return dict(title=str(i), file="a", line=1, failureScenario="case", focused=focused)
        job = dict(rows_a=[row(1)], rows_b=[row(2), row(3), row(4, True)],
                   recorded_pairs=[["A1", "B1"]], map_a={"A1":"A1"},
                   map_b=remap("case", "B", range(3), False))
        (key, variant), = list(targeted(job))
        self.assertEqual(key, "SA1_")
        self.assertEqual(list(variant["map_b"].values()), ["B3","B2","B1"])
        self.assertEqual(job["map_b"]["B1"], "B1")
        self.assertIn("- B1: 4", variant["prompt"])
        self.assertEqual(indices('{"pairs":[{"a":"A1","b":"B3"}]}', variant),
                         ({("A1","B1")}, [(0,2)]))

    def test_reused_slot_is_not_silently_counted(self):
        job = dict(map_a={"A1":"A1"}, map_b={"B1":"B1", "B2":"B2"})
        with self.assertRaisesRegex(ValueError, "Reused"):
            indices('{"pairs":[{"a":"A1","b":"B1"},{"a":"A1","b":"B2"}]}', job)

    def test_pair_screen_remaps_order_and_hides_ids(self):
        batches = orders("case", {"first-id":1,"second-id":2}, "seed", "prompt")
        a,b = batches["forward"], batches["reverse"]
        self.assertNotIn("first-id", a["prompt"])
        self.assertEqual(a["mapping"]["K1"], b["mapping"]["K2"])
        self.assertEqual(a["mapping"]["K2"], b["mapping"]["K1"])

    def test_invalid_screen_answer_is_not_a_negative(self):
        row = dict(key="K1", inspect=False, reason="covered")
        for answers in ([], [row,row], [dict(row, key="K2")], [dict(row, inspect="false")],
                        [dict(row, reason=" ")]):
            with self.assertRaises(ValueError):
                selections(json.dumps(dict(answers=answers)), {"K1":"F1"})
        with self.assertRaisesRegex(ValueError, "Repeated"):
            decode('{"answers": [], "answers": []}')

    def test_disputed_does_not_count_as_confirmed(self):
        result = tally({"a"}, {"a":"disputed","b":"residual","c":"covered"})
        self.assertEqual(result["by_consensus"], {"disputed":1})
        self.assertEqual(result["skipped_residuals"], ["b"])

    def test_saved_results(self):
        data = json.loads((HERE / "frontier-screen.json").read_text())
        pairing = data["pairing"]
        self.assertEqual(len(pairing["unchanged_residuals"]), 4)
        self.assertEqual(pairing["comparisons"]["O1_P1"]["shared"], 28)
        for model in ("opus","sonnet"):
            self.assertFalse(data["screen"][model]["passed"])
            self.assertTrue(data["coverage"][model]["passed"])
            for order in ("forward","reverse"):
                self.assertEqual(data["coverage"][model]["fix"][order]["by_consensus"],
                                 dict(residual=3, covered=1, disputed=1))
                self.assertEqual(data["transfer"][model][order], sorted(["review-119/F1"] + [
                    c + "/" + arm for c in ("quota","indexes","excerpt") for arm in ("supported","trap")]))
        d = data["diagnostics"]
        self.assertEqual(d["timeout_only"]["rejected"], d["original"]["rejected"])
        self.assertEqual(d["catch_only"]["timeout"], d["original"]["timeout"])
        self.assertEqual(d["both"]["rejected"], "start")
        self.assertEqual(d["both"]["timeout"], "timeout")
        for k in ("cancelled","killed","returned_error","unexpected_success"):
            self.assertEqual({v[k] for v in d.values()}, {d["original"][k]})

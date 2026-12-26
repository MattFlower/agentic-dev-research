"""Synthetic tests of the independent paired evidence audit. No live inputs."""
from copy import deepcopy
import unittest
from unittest.mock import patch

from pair_evidence import crossed, stats, verify, visible


class PairEvidenceTests(unittest.TestCase):
    def setUp(self):
        def side(n):
            return dict(reviewer=n, slot=0, title="same", file="src/example", line=1,
                        failureScenario=("lost second event", "state not restored")[n])
        p = dict(findingId="F2", preSortId="F1", finalTier="fix", slotA=0, slotB=0,
                 leadReviewer=1, sideA=side(0), sideB=side(1))
        self.capture = dict(reviewerFindingCounts=[1, 1], acceptedPairs=[p])
        self.f = dict(side(1), id="F2", corroborated=True, tier="fix", security=False,
                      grounded=True, check=dict(holds="yes"))
        self.report = dict(findings=[dict(id="F1", tier="ask", corroborated=False), self.f])

    def block(self):
        items, candidates, remapped = visible(self.report, self.capture)
        return dict(report=self.report, capture=self.capture, items=items,
                    candidates=candidates, remapped=remapped)

    def test_uses_selected_reviewer_and_final_id(self):
        b = self.block()
        self.assertEqual(b["candidates"], {"F2"})
        self.assertEqual(b["items"]["F2"]["other"]["failureScenario"], "lost second event")
        self.assertEqual(b["remapped"], 1)
        self.capture["acceptedPairs"][0]["leadReviewer"] = 0
        with self.assertRaises(ValueError):
            self.block()

    def test_no_visible_pairs_means_no_provider_calls(self):
        self.f["tier"] = self.capture["acceptedPairs"][0]["finalTier"] = "withheld"
        b = self.block()
        with patch("pair_evidence.obtain") as call:
            self.assertEqual(verify(b, None, "case", True), ([], []))
            call.assert_not_called()
        self.assertEqual(stats(b, [])["ask"], 1)
        self.assertEqual(stats(b, [])["visible"], 0)

    def test_control_swaps_only_other_accounts(self):
        b = dict(candidates={"F1", "F2"}, sources={"path": "text"}, items={
            fid: dict(lead=dict(line=i), other=dict(line=i)) for i, fid in enumerate(("F1", "F2"), 1)})
        original = deepcopy(b)
        control = crossed(b)
        self.assertEqual(b, original)
        self.assertEqual(control["items"]["F1"]["other"], b["items"]["F2"]["other"])
        self.assertEqual(control["items"]["F1"]["lead"], b["items"]["F1"]["lead"])
        b["items"]["F1"]["other"]["line"] = 3
        with self.assertRaises(ValueError):
            crossed(b)

    def test_duplicate_and_missing_slots_are_errors(self):
        p = self.capture["acceptedPairs"][0]
        self.capture["acceptedPairs"].append(deepcopy(p))
        with self.assertRaises(ValueError):
            self.block()
        self.capture["acceptedPairs"].clear()
        with self.assertRaises(ValueError):
            self.block()

    def test_require_two_verified_votes_and_count_one_request(self):
        orders = [dict(name=o, shape="array", fenced=False, checks={"F2": dict(flagged=True, exact=True,
                  verdict="additional")}) for o in ("forward", "reverse")]
        with self.assertRaises(ValueError):
            stats(self.block(), orders[:1])
        self.assertEqual(stats(self.block(), orders)["both"], 1)
        orders[1]["checks"]["F2"].update(flagged=False, exact=False)
        self.assertEqual(stats(self.block(), orders)["once"], 1)
        for change in (dict(security=True), dict(grounded=False), dict(check=None)):
            old = self.f.copy()
            self.f.update(change)
            self.assertFalse(self.block()["candidates"])
            self.f.update(old)
        self.capture["acceptedPairs"][0]["sideA"]["file"] = "src/other"
        self.assertFalse(self.block()["candidates"])
        self.capture["acceptedPairs"][0]["sideA"]["file"] = self.f["file"]
        for tier in ("ask", "follow_up"):
            self.f["tier"] = self.capture["acceptedPairs"][0]["finalTier"] = tier
            self.assertTrue(self.block()["items"])
            self.assertFalse(self.block()["candidates"])

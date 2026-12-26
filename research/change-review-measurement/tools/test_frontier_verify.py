"""Offline checks for the frontier verification study. No private fixtures required."""
import json
from unittest import TestCase

from frontier_patch_check import matched
from frontier_verify import canonical, packet, screen_result
from frontier_verify_score import compare, decision, summary, verdicts


class VerificationTests(TestCase):
    def test_preserving_context_does_not_add_a_finding_or_control(self):
        def item(file):
            return {"lead": {"file": file}, "other": {"file": file}}
        block = dict(items={"a": item("x"), "b": item("y")}, request="request",
                     controls={"trap": item("z")}, sources={"x": "X", "y": "Y", "z": "Z"})
        small, large = (packet(block, ["b"], retain=keep) for keep in (False, True))
        self.assertEqual(small["mapping"], {"K1": "b"})
        self.assertEqual(small["mapping"], large["mapping"])
        self.assertEqual(small["sources"], {"y": "Y"})
        self.assertEqual(large["sources"], {"x": "X", "y": "Y"})
        self.assertEqual(small["prompt"].split('"sources"')[0], large["prompt"].split('"sources"')[0])
        for invalid in ([], ["b", "b"]):
            with self.assertRaises(ValueError):
                packet(block, invalid)

    def test_maps_roundtrip_and_fail_open_to_full_code_review(self):
        mapping = {"K1": "a", "K2": "b"}
        rows = {k: dict(inspect=i == 0, reason="trace") for i, k in enumerate(mapping)}
        def read(payload):
            return screen_result({"reply": {"result": json.dumps(payload)}}, {"mapping": mapping})
        self.assertEqual(read(rows), ("map", {"a"}))
        self.assertEqual(read({"answers": rows}), ("nested_map", {"a"}))
        array = [dict(key=k, **v) for k, v in rows.items()]
        self.assertEqual(read({"answers": array[::-1]}), ("array", {"a"}))
        for malformed in ({"K1": rows["K1"]}, {"answers": [array[0], array[0]]},
                          {"answers": rows | {"K3": rows["K1"]}}, None,
                          rows | {"K1": array[0]}, rows | {"K2": dict(inspect=0, reason="why")}):
            self.assertEqual(read(malformed), ("fallback_all", {"a", "b"}))
        with self.assertRaises(ValueError):
            canonical('{"K1": {}, "K2": {}, "K2": {}}', mapping)

    def test_exact_quote_must_be_from_the_named_file(self):
        row = dict(verdict="additional", file="p", quote="the exact quote", reason="why", test="trigger")
        self.assertTrue(decision(row, {"p": "with the exact quote"})["flagged"])
        for sources in ({"p": "the exact  quote"}, {"q": "the exact quote"}, {}):
            self.assertFalse(decision(row, sources)["flagged"])
        with self.assertRaises(ValueError):
            decision(dict(row, test=""), {"p": "the exact quote"})
        with self.assertRaises(ValueError):
            decision(dict(row, verdict="covered"), {"p": "the exact quote"})
        with self.assertRaises(ValueError):
            verdicts({"mapping": {"K1": "a"}, "sources": {}},
                     {"reply": {"result": '{"answers": []}'}})

    def test_filtering_and_reclassification_are_separate(self):
        positive = dict(flagged=True, verdict="additional", exact=True)
        negative = dict(flagged=False, verdict="covered", exact=True)
        unverified = dict(flagged=False, verdict="additional", exact=False)
        arms = {"all": {"a": positive, "b": positive, "c": negative},
                "selected": {"b": unverified, "c": positive}}
        self.assertEqual(compare(arms), dict(filtered=["a"], only_all=["b"], only_selected=["c"]))
        result = summary(arms["selected"], {k: dict(consensus="residual") for k in "ab"})
        self.assertEqual(result["missing"], ["a", "b"])
        self.assertEqual(result["unverified"], ["b"])
        self.assertEqual(result["unchecked"], ["a"])
        self.assertEqual(result["counts"], {"transfer": 1})

    def test_matching_prefers_the_same_generator_and_instruction(self):
        row = dict(case="one", typecheck=True, guards=True, primary=True, regressions=0,
                   arm="related", model="a", outcome="incomplete", secondary="fail", job="job03")
        yes = dict(row, outcome="complete", secondary="pass", job="job04")
        self.assertEqual(matched([dict(yes, model="b", job="job01"),
                                  dict(yes, arm="lead", job="job02"), row, yes], "one"), (row, yes))
        with self.assertRaises(ValueError):
            matched([row, dict(yes, guards=False)], "one")


class RecordedChecks(TestCase):
    def test_controls_and_source_context(self):
        from frontier_screen import HERE
        report = json.loads((HERE / "frontier-verification.json").read_text())
        self.assertEqual(report["stages"]["screen"]["formats"], dict(array=1, map=6, nested_map=7))
        for order in ["forward", "reverse"]:
            self.assertEqual(report["by_order"][order]["changes"]["filtered"], [])
            for path in (report, report["single"]):
                summary = path["by_order"][order]
                self.assertEqual(summary["controls"], ["excerpt/supported", "indexes/supported"])
                self.assertEqual(summary["all"]["checked"], 25)
                self.assertIn("review-069/F4", summary["all"]["flags"])
        for study in ("context", "status"):
            for job, expected in (("job168", True), ("job056", False)):
                for kind in ("selected", "retained"):
                    runs = report[study]["contrasts"][job][kind]["runs"]
                    self.assertEqual([r["answers"]["review-069/F4"]["flagged"] for r in runs],
                                     [expected and kind == "retained"] * 2)

    def test_poller_control_and_repair_pairs(self):
        from frontier_screen import HERE
        variants = json.loads((HERE / "frontier-poller.json").read_text())
        self.assertEqual({k for k, v in variants.items() if v["clears_stale"]},
                         {"always_continue", "when_ready"})
        self.assertTrue(variants["nudge"]["nudge"])
        self.assertFalse(variants["original"]["nudge"])
        self.assertTrue(all(v["preserves_new"] and not v["regressions"] for v in variants.values()))
        report = json.loads((HERE / "frontier-verification.json").read_text())
        self.assertEqual(report["patches"]["sonnet"]["missed"], ["status"])
        self.assertEqual(report["patches"]["opus"]["missed"], ["excerpt", "quota", "status"])
        self.assertTrue(all(not scores["stale"] for scores in report["patches"].values()))

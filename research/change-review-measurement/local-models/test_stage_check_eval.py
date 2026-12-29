#!/usr/bin/env python3
"""Synthetic-fixture unit tests for stage_check_eval.py."""
import json
from pathlib import Path
import tempfile
import unittest

import stage_check_eval as sc


class StageCheckEvalTests(unittest.TestCase):
    def test_tempest_place_exact_rules(self):
        self.assertEqual(sc.tempest_place("yes", "change", "none", False), "fix")
        self.assertEqual(sc.tempest_place("yes", "change", "required_otherwise", True), "fix")
        self.assertEqual(sc.tempest_place("yes", "change", "stated", False), "ask")
        self.assertEqual(sc.tempest_place("yes", "change", "none", False, may_be_follow_up=True), "ask")
        self.assertEqual(sc.tempest_place("yes", "new_path", "none", False), "ask")
        self.assertEqual(sc.tempest_place("yes", "before", "none", False), "follow_up")
        self.assertEqual(sc.tempest_place("yes", "before", "stated", False), "follow_up")
        self.assertEqual(sc.tempest_place("yes", "before", "stated", True), "withheld")
        self.assertEqual(sc.tempest_place("no", "change", "none", False), "withheld")
        self.assertEqual(sc.tempest_place("unsure", "change", "none", False), "withheld")

    def test_verify_quote_request_and_files(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            bdir = root / "base"
            hdir = root / "head"
            (bdir / "src").mkdir(parents=True)
            (hdir / "src").mkdir(parents=True)
            (hdir / "src/a.ts").write_text("// intentionally keep legacy output format\nexport const x = 1;\n")
            req = "Do not purge append-only history on reset."
            self.assertTrue(sc.verify_quote("Do not purge append-only history", "request", req, bdir, hdir))
            self.assertFalse(sc.verify_quote("short", "request", req, bdir, hdir))
            self.assertTrue(sc.verify_quote("intentionally keep legacy output format", "src/a.ts:1", req, bdir, hdir))
            self.assertFalse(sc.verify_quote("nonexistent synthetic quotation text", "src/a.ts:1", req, bdir, hdir))

    def test_parse_check_response_strict_validation(self):
        raw = json.dumps({
            "findings": [
                {"key": "F1", "holds": "yes", "cause": "change", "intent": "none", "quote": "", "source": "", "hand_off": "fix", "why": "Added null dereference."},
                {"key": "F2", "holds": "yes", "cause": "before", "intent": "none", "quote": "", "source": "", "hand_off": "drop", "why": "Existed identically in base."},
            ]
        })
        p = sc.parse_check_response(raw, ["F1", "F2"])
        self.assertTrue(p["usable"])
        self.assertEqual(p["answers"]["F1"]["cause"], "change")
        self.assertEqual(p["answers"]["F2"]["cause"], "before")

        # Duplicate key must mark unusable
        dup_raw = json.dumps({
            "findings": [
                {"key": "F1", "holds": "yes", "cause": "change", "intent": "none", "quote": "", "source": "", "hand_off": "fix", "why": "a"},
                {"key": "F1", "holds": "yes", "cause": "before", "intent": "none", "quote": "", "source": "", "hand_off": "drop", "why": "b"},
            ]
        })
        p_dup = sc.parse_check_response(dup_raw, ["F1"])
        self.assertFalse(p_dup["usable"])
        self.assertEqual(p_dup["duplicate_keys"], ["F1"])

    def test_score_check_run_counts_older_scope_creep_and_required(self):
        rows_meta = {
            "review-001/F1": ["real", 0, "fix", "fix", "fix", "fix"],
            "review-001/F2": ["older", None, "fix", "follow_up", "follow_up", "fix"],
            "review-001/F3": ["not_real", None, "withheld", "withheld", "withheld", "withheld"],
        }
        rec = {
            "id": "check__review-001-b0",
            "case": "review-001",
            "keys": ["F1", "F2", "F3"],
            "error": None,
            "parsed": {"usable": True, "duplicate_keys": [], "missing_keys": [], "extra_keys": [], "invalid_enum_keys": [], "blank_why_keys": []},
            "placed": {"F1": "fix", "F2": "follow_up", "F3": "withheld"},
            "answers_meta": {
                "F1": {"holds": "yes", "cause": "change", "intent": "none", "quote_found": False, "tier": "fix"},
                "F2": {"holds": "yes", "cause": "before", "intent": "none", "quote_found": False, "tier": "follow_up"},
                "F3": {"holds": "no", "cause": "before", "intent": "none", "quote_found": False, "tier": "withheld"},
            },
            "telemetry": {"wall_ms": 1000.0, "finish_reason": "stop", "reasoning_tokens": 0, "reasoning_chars": 0},
        }
        res = sc.score_check_run([rec], rows_meta)
        c = res["common"]
        self.assertEqual(c["required_fix"], 1)
        self.assertEqual(c["fix_older"], 0)
        self.assertEqual(c["cause_attribution"]["older_kept_out_of_fix_rate"], 1.0)
        self.assertEqual(c["cause_attribution"]["not_real_withheld"], 1)
        self.assertEqual(c["vs_opus_5_5_high"]["opus_check_B"]["exact_tier_agreement_rate"], 1.0)

    def test_load_check_cohort_rejects_invalid_batch_size(self):
        with self.assertRaises(ValueError):
            sc.load_check_cohort(Path("/nonexistent"), batch_size=0)

    def test_exec_snapshot_tool_read_grep_list_and_traversal_guard(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            bdir = root / "base"
            hdir = root / "head"
            (bdir / "src").mkdir(parents=True)
            (hdir / "src").mkdir(parents=True)
            (bdir / "src/a.py").write_text("def old():\n    return 1\n")
            (hdir / "src/a.py").write_text("def new():\n    return MAGIC\n")
            (hdir / "src/b.py").write_text("MAGIC = 42\n")

            r = sc.exec_snapshot_tool("read_file", {"tree": "head", "path": "src/b.py", "start_line": 1, "end_line": 5}, bdir, hdir, root, "a", "b")
            self.assertIn("MAGIC = 42", r)
            g = sc.exec_snapshot_tool("grep_code", {"tree": "head", "pattern": "MAGIC"}, bdir, hdir, root, "a", "b")
            self.assertIn("head/src/a.py:2:", g)
            self.assertIn("head/src/b.py:1:", g)
            ls = sc.exec_snapshot_tool("list_files", {"tree": "base"}, bdir, hdir, root, "a", "b")
            self.assertIn("src/a.py", ls)
            # Path traversal must be rejected
            bad = sc.exec_snapshot_tool("read_file", {"tree": "head", "path": "../base/src/a.py", "start_line": 1, "end_line": 5}, bdir, hdir, root, "a", "b")
            self.assertTrue(bad.startswith("ERROR:"))

    def test_build_check_json_schema_and_route_variant(self):
        schema = sc.build_check_json_schema(["F1", "F2", "F3"])
        fs = schema["json_schema"]["schema"]["properties"]["findings"]
        self.assertEqual(fs["minItems"], 3)
        self.assertEqual(fs["maxItems"], 3)
        self.assertEqual(fs["items"]["properties"]["key"]["enum"], ["F1", "F2", "F3"])
        body = sc.build_check_body("route")
        self.assertIn("Compare the described entry point", body)
        self.assertLess(body.index("Compare the described entry point"), body.index("3. `intent`:"))


if __name__ == "__main__":
    unittest.main()

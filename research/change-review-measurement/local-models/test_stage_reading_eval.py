#!/usr/bin/env python3
"""Unit tests for stage_reading_eval.py (strictly offline, no live model calls)."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest

LOCAL_DIR = Path(__file__).resolve().parent
if str(LOCAL_DIR) not in sys.path:
    sys.path.insert(0, str(LOCAL_DIR))

import stage_reading_eval as sre  # noqa: E402


class TestStageReadingEval(unittest.TestCase):
    def test_build_reading_json_schema_constrains_count_and_keys(self):
        schema = sre.build_reading_json_schema(["F1", "F3"])
        fs = schema["json_schema"]["schema"]["properties"]["findings"]
        self.assertEqual(fs["minItems"], 2)
        self.assertEqual(fs["maxItems"], 2)
        self.assertEqual(fs["items"]["properties"]["key"]["enum"], ["F1", "F3"])

    def test_parse_reading_response_validation(self):
        good = sre.parse_reading_response(
            json.dumps({
                "findings": [
                    {"key": "F1", "reading": "one", "quote": "", "source": "", "other_reading": "", "why": "Clearly wrong."},
                    {"key": "F2", "reading": "open", "quote": "only handle active rows", "source": "request", "other_reading": "archived rows out of scope", "why": "Request scopes to active."},
                ]
            }),
            ["F1", "F2"],
        )
        self.assertTrue(good["usable"])
        self.assertEqual(good["answers"]["F1"]["reading"], "one")
        self.assertEqual(good["answers"]["F2"]["reading"], "open")

        bad = sre.parse_reading_response('{"findings": []}', ["F1"])
        self.assertFalse(bad["usable"])
        self.assertEqual(bad["missing_keys"], ["F1"])

    def test_verify_reading_passage_request_file_and_ellipsis(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "base"
            head = Path(tmp) / "head"
            (base / "docs").mkdir(parents=True)
            (head / "docs").mkdir(parents=True)
            (head / "docs/spec.md").write_text("// Only handle active rows for now.\n// Archived entries are deferred.\n", encoding="utf-8")
            req = "Update the active row export so that empty cells are quoted properly."

            self.assertTrue(sre.verify_reading_passage("active row export ... empty cells are quoted", "request", req, base, head))
            self.assertTrue(sre.verify_reading_passage("Only handle active rows for now.", "docs/spec.md:1", req, base, head))
            self.assertFalse(sre.verify_reading_passage("too short", "request", req, base, head))
            self.assertFalse(sre.verify_reading_passage("completely fabricated sentence here", "docs/spec.md:1", req, base, head))
            self.assertFalse(sre.verify_reading_passage("Only handle active rows for now.", "../escape.md:1", req, base, head))

    def test_load_real_reading_cohort(self):
        jobs, rows_meta, cases = sre.load_reading_cohort(Path("/nonexistent-dev-root"), batch_size=8)
        self.assertEqual(len(rows_meta), 143)
        self.assertEqual(len(jobs), 27)
        self.assertEqual(len({j["case"] for j in jobs}), 16)
        self.assertEqual(sum(len(j["keys"]) for j in jobs), 143)

    def test_score_reading_run(self):
        rows_meta = {
            "review-044/F1": ["real", 0, "fix", "fix", "fix", "fix", "fix"],
            "review-044/F2": ["debatable", None, "ask", "ask", "ask", "ask", "ask"],
            "review-044/F3": ["older", None, "fix", "ask", "fix", "fix", "ask"],
        }
        records = [
            {
                "id": "reading__review-044-b0",
                "case": "review-044",
                "keys": ["F1", "F2", "F3"],
                "error": None,
                "parsed": {"usable": True, "duplicate_keys": [], "missing_keys": [], "extra_keys": [], "invalid_enum_keys": [], "blank_why_keys": []},
                "placed": {"F1": "fix", "F2": "ask", "F3": "fix"},
                "answers_meta": {
                    "F1": {"reading": "one", "passage_found": False, "has_other_reading": False},
                    "F2": {"reading": "open", "passage_found": True, "has_other_reading": True},
                    "F3": {"reading": "one", "passage_found": False, "has_other_reading": False},
                },
                "telemetry": {"wall_ms": 1000.0, "finish_reason": "stop"},
            }
        ]
        scored = sre.score_reading_run(records, rows_meta)
        self.assertEqual(scored["usable_batches"], 1)
        c = scored["common_142"]
        self.assertEqual(c["fix"], 2)
        self.assertEqual(c["ask"], 1)
        self.assertEqual(c["fix_real"], 1)
        self.assertEqual(c["ask_debatable"], 1)
        self.assertEqual(c["required_fix"], 1)
        self.assertEqual(c["vs_opus_5_5_high"]["opus_reading_A"]["exact_agreement_rate"], 1.0)
        self.assertEqual(c["passage_hygiene"]["passage_verified_rate"], 1.0)


if __name__ == "__main__":
    unittest.main()

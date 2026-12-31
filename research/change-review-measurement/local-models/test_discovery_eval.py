#!/usr/bin/env python3
"""Unit tests for discovery_eval.py (strictly offline, no live model calls)."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest

LOCAL_DIR = Path(__file__).resolve().parent
if str(LOCAL_DIR) not in sys.path:
    sys.path.insert(0, str(LOCAL_DIR))

import discovery_eval as de  # noqa: E402


class TestDiscoveryEval(unittest.TestCase):
    def test_normalize_rel_path(self):
        self.assertEqual(de.normalize_rel_path("./head/src/a.ts"), "src/a.ts")
        self.assertEqual(de.normalize_rel_path("b/src/a.ts"), "src/a.ts")
        self.assertEqual(de.normalize_rel_path("src\\sub\\a.ts"), "src/sub/a.ts")
        self.assertEqual(de.normalize_rel_path("base/./x.py"), "x.py")

    def test_parse_discovery_response_valid_and_empty(self):
        empty = de.parse_discovery_response('{"findings": []}')
        self.assertTrue(empty["usable"])
        self.assertEqual(empty["findings"], [])

        good = de.parse_discovery_response(json.dumps({
            "findings": [
                {
                    "title": "Off by one in cursor slice",
                    "file": "head/src/cursor.ts",
                    "line": 12,
                    "origin": "introduced",
                    "consequence": "wrong_result",
                    "trigger": "normal_use",
                    "failure_scenario": "Empty array slices past end",
                    "evidence": "cursor.ts:12 uses <= length",
                    "why": "Added in this change.",
                },
                {
                    "title": "",
                    "file": "src/bad.ts",
                    "line": 5,
                },
            ]
        }))
        self.assertTrue(good["usable"])
        self.assertEqual(len(good["findings"]), 1)
        self.assertEqual(good["dropped_malformed"], 1)
        self.assertEqual(good["findings"][0]["file"], "src/cursor.ts")
        self.assertEqual(good["findings"][0]["line"], 12)

        fenced_arr = de.parse_discovery_response(
            '```json\n[{"title": "Bug A", "file": "src/x.ts", "line": 7, "origin": "introduced", '
            '"consequence": "wrong_result", "trigger": "normal_use", "failure_scenario": "s", '
            '"evidence": "e", "why": "w"}]\n```'
        )
        self.assertTrue(fenced_arr["usable"])
        self.assertEqual(fenced_arr["extraction_mode"], "fenced_array")
        self.assertEqual(len(fenced_arr["findings"]), 1)
        self.assertEqual(fenced_arr["findings"][0]["line"], 7)

    def test_evaluate_grounding_and_traversal_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            head = Path(tmp)
            (head / "src").mkdir()
            (head / "src/a.ts").write_text("l1\nl2\nl3\n", encoding="utf-8")
            findings = [
                {"title": "T1", "file": "src/a.ts", "line": 2, "failure_scenario": "s", "evidence": "e", "why": "w", "origin": "introduced"},
                {"title": "T2", "file": "src/a.ts", "line": 99, "failure_scenario": "s", "evidence": "e", "why": "w", "origin": "introduced"},
                {"title": "T3", "file": "../outside.ts", "line": 1, "failure_scenario": "s", "evidence": "e", "why": "w", "origin": "introduced"},
                {"title": "T4", "file": "src/missing.ts", "line": 1, "failure_scenario": "", "evidence": "e", "why": "w", "origin": "pre_existing"},
            ]
            g = de.evaluate_grounding(findings, head, {"src/a.ts"})
            self.assertTrue(g[0]["file_exists"] and g[0]["line_in_range"] and g[0]["in_diff"] and g[0]["complete_fields"])
            self.assertTrue(g[1]["file_exists"] and not g[1]["line_in_range"])
            self.assertFalse(g[2]["file_exists"])
            self.assertFalse(g[3]["file_exists"] or g[3]["complete_fields"])

    def test_score_location_recall_and_projection(self):
        refs_by_case = {
            "review-001": [
                {"key": "review-001/F1", "case": "review-001", "id": "F1", "file": "src/a.ts", "line": 50,
                 "reviewers": ["claude", "codex"], "checked": True, "label": "real", "required_id": 0},
                {"key": "review-001/F2", "case": "review-001", "id": "F2", "file": "src/b.ts", "line": 100,
                 "reviewers": ["codex"], "checked": True, "label": "older", "required_id": None},
                {"key": "review-001/F3", "case": "review-001", "id": "F3", "file": "src/c.ts", "line": 10,
                 "reviewers": ["codex"], "checked": True, "label": "not_real", "required_id": None},
            ]
        }
        cands_by_case = {
            "review-001": [
                {"file": "src/a.ts", "line": 65, "origin": "introduced"},
                {"file": "src/b.ts", "line": 105, "origin": "pre_existing"},
                {"file": "src/novel.ts", "line": 20, "origin": "introduced"},
            ]
        }
        s_all = de.score_location_recall(cands_by_case, refs_by_case, radius=25, exclude_pre_existing_origin=False)
        self.assertEqual(s_all["required_unique"]["hit"], 1)
        self.assertEqual(s_all["by_reference_category"]["real"]["hit"], 1)
        self.assertEqual(s_all["by_reference_category"]["older"]["hit"], 1)
        self.assertEqual(s_all["by_reference_category"]["not_real"]["hit"], 0)
        self.assertEqual(s_all["candidate_projection"]["near_real"], 1)
        self.assertEqual(s_all["candidate_projection"]["near_older"], 1)
        self.assertEqual(s_all["candidate_projection"]["unjudged_novel_location"], 1)

        s_in = de.score_location_recall(cands_by_case, refs_by_case, radius=25, exclude_pre_existing_origin=True)
        self.assertEqual(s_in["total_candidates"], 2)
        self.assertEqual(s_in["by_reference_category"]["older"]["hit"], 0)

    def test_match_pass_findings_repeatability(self):
        refs = {
            "review-001": [
                {"key": "review-001/F1", "case": "review-001", "id": "F1", "file": "src/a.ts", "line": 50,
                 "reviewers": ["codex"], "checked": True, "label": "real", "required_id": 0},
            ]
        }
        p1 = {"review-001": [{"file": "src/a.ts", "line": 48}, {"file": "src/x.ts", "line": 10}]}
        p2 = {"review-001": [{"file": "src/a.ts", "line": 55}, {"file": "src/y.ts", "line": 20}]}
        rep = de.match_pass_findings(p1, p2, refs, radius=25)
        self.assertEqual(rep["matched_pairs"], 1)
        self.assertEqual(rep["union_findings"], 3)
        self.assertAlmostEqual(rep["jaccard_overlap"], 1 / 3, places=4)
        self.assertEqual(rep["real_target_stability"]["hit_by_both"], 1)
        self.assertEqual(rep["required_target_stability"]["hit_by_both"], 1)

    def test_load_real_cohort_and_frontier_baselines(self):
        case_ids, cases, refs_by_case, rows_meta = de.load_discovery_cohort(Path("/nonexistent-dev-root"))
        self.assertEqual(len(case_ids), 17)
        self.assertEqual(len(rows_meta), 258)
        self.assertEqual(sum(len(v) for v in refs_by_case.values()), 352)
        fb = de.compute_frontier_baselines(refs_by_case, radius=25)
        self.assertEqual(fb["opus_5_5_xhigh_claude"]["exact_semantic"]["real"], 36)
        self.assertEqual(fb["opus_5_5_xhigh_claude"]["exact_semantic"]["required_unique"], 4)
        self.assertEqual(fb["gpt_6_2_astra_medium_codex"]["exact_semantic"]["real"], 101)
        self.assertEqual(fb["gpt_6_2_astra_medium_codex"]["exact_semantic"]["required_unique"], 13)

    def test_checklist_sections_and_deduplication(self):
        self.assertEqual(de.build_checklist_section("baseline"), "")
        chk = de.build_checklist_section("checklist")
        self.assertIn("1. **Missed sibling / second path:**", chk)
        self.assertIn("10. **Concurrency race, TOCTOU, or stale async response:**", chk)
        self.assertEqual(len(de.SPLIT_LENSES), 3)
        for _, ltext in de.SPLIT_LENSES:
            sp = de.build_checklist_section("split", lens_text=ltext)
            self.assertIn("# Focused error-type audit lens", sp)

        chk2 = de.build_checklist_section("checklist-v2")
        self.assertIn("3. **Precedence, override, ordering, fallback, or selection logic:**", chk2)
        self.assertIn("9. **Persistence, SQL/query, transaction, & schema/migration drift:**", chk2)
        self.assertIn("12. **Retries, idempotency, & lifecycle/resource cleanup:**", chk2)
        self.assertEqual(len(de.SPLIT_LENSES_V2), 3)
        for _, ltext in de.SPLIT_LENSES_V2:
            sp2 = de.build_checklist_section("split-v2", lens_text=ltext)
            self.assertIn("# Focused error-type audit lens", sp2)

        merged = de.deduplicate_findings([
            {"file": "src/a.ts", "line": 40, "title": "A"},
            {"file": "src/a.ts", "line": 55, "title": "A-dup"},
            {"file": "src/a.ts", "line": 120, "title": "B"},
            {"file": "src/b.ts", "line": 42, "title": "C"},
        ], radius=25)
        self.assertEqual([f["title"] for f in merged], ["A", "B", "C"])

    def test_direct_loopback_client_guards(self):
        c = de.DirectLoopbackOpenAIClient("http://127.0.0.1:8000", "glm-5.3-flash")
        self.assertEqual(c.endpoint, "http://127.0.0.1:8000")
        self.assertEqual(c.expected_model, "glm-5.3-flash")
        with self.assertRaises(ValueError):
            de.DirectLoopbackOpenAIClient("https://api.openai.com", "glm-5.3-flash")
        with self.assertRaises(ValueError):
            de.DirectLoopbackOpenAIClient("http://127.0.0.1:8000", "unknown-model")


if __name__ == "__main__":
    unittest.main()

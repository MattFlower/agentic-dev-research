#!/usr/bin/env python3
"""Synthetic-fixture unit tests for harm_cohort_audit.py (strictly offline, no real text)."""
import json
from pathlib import Path
import tempfile
import unittest

import harm_cohort_audit as hca


def _make_case(cid: str, pr: int, prompt: str, split: str = "dev", defects=None) -> dict:
    return {
        "id": cid,
        "split": split,
        "source": f"pr #{pr} review round-1 @ deadbeef",
        "base": "11111111aaaa",
        "head": "22222222bbbb",
        "input": {"prompt": prompt},
        "defects": defects or [],
    }


class HarmCohortAuditTests(unittest.TestCase):
    def test_refuses_non_dev_split(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "dev.json"
            p.write_text(json.dumps({
                "cases": [
                    _make_case("review-001", 10, "prompt A", split="dev"),
                    _make_case("review-002", 11, "prompt B", split="held_out"),
                ]
            }))
            with self.assertRaises(ValueError):
                hca.load_verified_dev_cases(p)

    def test_refuses_eval_dev_mismatch(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            p = root / "dev.json"
            p.write_text(json.dumps({"cases": [_make_case("review-001", 10, "prompt A")]}))
            ev = root / "eval-dev"
            ev.mkdir()
            (ev / "review-001.1.json").write_text("{}")
            (ev / "review-999.1.json").write_text("{}")
            with self.assertRaises(ValueError):
                hca.load_verified_dev_cases(p, ev)

    def test_pr_registry_novelty_and_defect_dedup(self):
        cases = {
            "review-001": _make_case("review-001", 100, "shared prompt 100", defects=[
                {"file": "src/a.ts", "lines": [10, 14], "severity": "major", "category": "privacy", "required": True, "summary": "synthetic privacy leak on export"},
            ]),
            "review-002": _make_case("review-002", 100, "shared prompt 100", defects=[
                {"file": "src/a.ts", "lines": [12, 16], "severity": "major", "category": "privacy", "required": True, "summary": "synthetic privacy leak on export v2"},
                {"file": "src/b.ts", "lines": [50, 55], "severity": "major", "category": "security", "required": True, "summary": "synthetic auth bypass"},
            ]),
            "review-003": _make_case("review-003", 200, "fresh prompt 200", defects=[
                {"file": "src/c.ts", "lines": [20, 22], "severity": "major", "category": "delivery", "required": True, "summary": "synthetic silent drop"},
            ]),
        }
        reg = hca.build_pr_registry(cases, {"review-001"})
        self.assertTrue(reg["pr_to_prompt_bijection"])
        self.assertEqual(reg["total_distinct_prs"], 2)
        self.assertEqual(reg["subset_prs_count"], 1)
        self.assertEqual(reg["fresh_prs_count"], 1)
        self.assertEqual(reg["cases"]["review-001"]["pr_novelty"], "subset_case")
        self.assertEqual(reg["cases"]["review-002"]["pr_novelty"], "related_revision_on_subset_pr")
        self.assertEqual(reg["cases"]["review-003"]["pr_novelty"], "fresh_pr")
        # 4 raw required defects collapse to 3 PR-deduplicated clusters (a.ts merges across 001 & 002)
        self.assertEqual(reg["required_defects_raw_total"], 4)
        self.assertEqual(reg["required_defects_dedup_total"], 3)
        self.assertEqual(
            reg["required_defects_dedup_by_novelty"],
            {"subset_case": 1, "related_revision_only": 1, "fresh_pr": 1},
        )

    def test_deduplicate_harm_items_clusters_same_pr_nearby_lines(self):
        items = [
            {
                "corpus_id": "C1", "case_id": "review-103", "pr": 421, "pr_novelty": "subset_case",
                "finding_id": "F7", "tier": "ask", "file": "src/cli/service.ts", "line": 450,
                "saved_harm": "serious", "blind_harm_verdict": "serious", "prox_required_defect_idxs": [],
            },
            {
                "corpus_id": "C1", "case_id": "review-106", "pr": 421, "pr_novelty": "subset_case",
                "finding_id": "F12", "tier": "ask", "file": "src/cli/service.ts", "line": 448,
                "saved_harm": "serious", "blind_harm_verdict": "serious", "prox_required_defect_idxs": [],
            },
            {
                "corpus_id": "C2", "case_id": "review-050", "pr": 384, "pr_novelty": "subset_case",
                "finding_id": "F8", "tier": "ask", "file": "src/pipeline/engine.ts", "line": 184,
                "saved_harm": "serious", "blind_harm_verdict": "serious", "prox_required_defect_idxs": [0],
            },
        ]
        res = hca.deduplicate_harm_items(items, line_window=15)
        self.assertEqual(res["raw_finding_instances"], 3)
        self.assertEqual(res["dedup_defect_clusters"], 2)
        self.assertEqual(res["distinct_prs"], 2)
        self.assertEqual(res["clusters_with_multiple_instances"], 1)
        self.assertEqual(res["clusters_with_any_blind_serious"], 2)

    def test_inspect_report_corpus_refuses_unknown_case_and_parses_harm_stage(self):
        with tempfile.TemporaryDirectory() as td:
            rdir = Path(td)
            cases = {
                "review-001": _make_case("review-001", 10, "prompt A", defects=[
                    {"file": "src/x.ts", "lines": [10, 12], "severity": "major", "category": "security", "required": True, "summary": "synthetic bug"}
                ])
            }
            reg = hca.build_pr_registry(cases, set())
            (rdir / "review-001.1.json").write_text(json.dumps({
                "harmStage": {
                    "batchSize": 8,
                    "inputs": [{"findingId": "F2", "inputKey": "F1", "batch": 0, "answered": True}],
                },
                "findings": [
                    {"id": "F1", "tier": "fix", "severity": "major", "title": "synthetic fix", "file": "src/x.ts", "line": 10, "corroborated": True, "check": {"harm": "unrated"}},
                    {"id": "F2", "tier": "ask", "severity": "major", "title": "synthetic ask", "file": "src/x.ts", "line": 11, "corroborated": False, "check": {"harm": "serious", "cause": "change", "reading": "open"}},
                ],
            }))
            summ, items = hca.inspect_report_corpus(
                "F1_test", "fresh_pr_haiku_ready", "saved_haiku", rdir, cases, reg["cases"], {}
            )
            self.assertEqual(summ["findings_total"], 1)
            self.assertEqual(summ["exact_harm_stage_batches"], 1)
            self.assertEqual(summ["saved_harm_counts"], {"serious": 1})
            self.assertTrue(items[0]["has_exact_harm_stage"])
            self.assertEqual(items[0]["exact_input_key"], "F1")
            self.assertEqual(items[0]["prox_required_defect_idxs"], [0])

            # Adding an unknown/held-out case file must fail closed
            (rdir / "review-999.1.json").write_text(json.dumps({"findings": []}))
            with self.assertRaises(ValueError):
                hca.inspect_report_corpus(
                    "F1_test", "fresh_pr_haiku_ready", "saved_haiku", rdir, cases, reg["cases"], {}
                )

    def test_privacy_verifier_catches_leaked_snippet(self):
        payload = {"case_id": "review-001", "count": 5}
        hca.verify_no_private_text_leak(payload, ["a long synthetic private title snippet here"])
        leaked = {"note": "contains a long synthetic private title snippet here inside"}
        with self.assertRaises(AssertionError):
            hca.verify_no_private_text_leak(leaked, ["a long synthetic private title snippet here"])

    def test_readiness_blocks_tier_b_when_ground_truth_missing(self):
        fresh = {"raw_finding_instances": 22, "dedup_defect_clusters": 18, "distinct_prs": 2, "clusters_with_any_blind_serious": 0}
        rel = {"raw_finding_instances": 64, "dedup_defect_clusters": 45, "distinct_prs": 6, "clusters_with_any_blind_serious": 0}
        p1 = {"agreed_serious_raw_count": 5, "agreed_serious_distinct_prs": [384, 421], "agreed_serious_dedup_clusters": 2}
        r = hca.evaluate_criteria_readiness(fresh, rel, p1)
        self.assertTrue(r["tier_a_offline_haiku_parity"]["ready_to_run_offline"])
        self.assertFalse(r["tier_a_offline_haiku_parity"]["can_support_production_promotion"])
        self.assertFalse(r["tier_b_promotion_gate"]["ready_for_promotion_decision"])
        self.assertEqual(r["tier_b_promotion_gate"]["status"], "BLOCKED_MISSING_GROUND_TRUTH_AND_FRESH_PR_COVERAGE")

    def test_audit_p1_calibration_handles_unusable_ratings(self):
        with tempfile.TemporaryDirectory() as td:
            rpath = Path(td) / "res.json"
            rpath.write_text(json.dumps({
                "runs": {
                    "harm-low-1": {
                        "score": {
                            "marked_serious": 1,
                            "agreed_serious_hit": 1,
                            "agreed_limited_fp": 0,
                            "ratings": {"review-001/F1": "serious", "review-001/F2": "unusable"},
                        }
                    }
                }
            }))
            cr = {
                "reconstructed": {
                    "blind": {
                        "review-001/F1": {"claude": "serious", "codex": "serious"},
                        "review-001/F2": {"claude": "limited", "codex": "limited"},
                    },
                    "runs": {
                        "haiku1": {"ratings": {"review-001/F1": "serious", "review-001/F2": "limited"}},
                        "haiku2": {"ratings": {"review-001/F1": "serious", "review-001/F2": "limited"}},
                    },
                }
            }
            p1_items = [
                {
                    "corpus_id": "P1", "case_id": "review-001", "pr": 10, "pr_novelty": "subset_case",
                    "finding_id": "F1", "tier": "ask", "file": "src/a.ts", "line": 10,
                    "saved_harm": None, "blind_harm_verdict": "serious", "prox_required_defect_idxs": [],
                    "label_verdict": "real", "label_introduced": True, "label_severity": "blocker", "label_is_required": True,
                },
                {
                    "corpus_id": "P1", "case_id": "review-001", "pr": 10, "pr_novelty": "subset_case",
                    "finding_id": "F2", "tier": "ask", "file": "src/a.ts", "line": 40,
                    "saved_harm": None, "blind_harm_verdict": "limited", "prox_required_defect_idxs": [],
                    "label_verdict": "debatable", "label_introduced": True, "label_severity": "minor", "label_is_required": False,
                },
            ]
            cal = hca.audit_p1_calibration(cr, p1_items, {"synth": rpath})
            stats = cal["saved_local_vs_haiku_on_p1"]["synth/harm-low-1"]
            self.assertEqual(stats["answered"], 1)
            self.assertEqual(stats["unanswered_or_unusable"], 1)
            self.assertEqual(stats["agree_haiku1_rate_of_total"], 0.5)
            self.assertEqual(stats["agree_haiku1_rate_of_answered"], 1.0)


if __name__ == "__main__":
    unittest.main()

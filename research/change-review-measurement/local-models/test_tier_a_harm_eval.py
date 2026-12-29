#!/usr/bin/env python3
"""Synthetic-fixture unit tests for tier_a_harm_eval.py (strictly offline, no real text)."""
import json
from pathlib import Path
import tempfile
import unittest

import benchmark as bm
import harm_cohort_audit as hca
import tier_a_harm_eval as ta


def _synth_tel(wall_ms=1200, rtok=0, rchars=0, finish="stop"):
    return {
        "wall_ms": wall_ms,
        "finish_reason": finish,
        "prompt_tokens": 500,
        "completion_tokens": 100 + rtok,
        "reasoning_tokens": rtok,
        "visible_tokens": 100,
        "cached_tokens": 0,
        "ttft_s": 0.1,
        "server_total_s": wall_ms / 1000.0,
        "prompt_eval_s": 0.1,
        "generation_s": 1.0,
        "prompt_tps": 5000.0,
        "generation_tps": 100.0,
        "content_chars": 200,
        "reasoning_chars": rchars,
        "mem_before_bytes": 50_000_000_000,
        "mem_after_bytes": 50_000_000_000,
        "actual_size_bytes": 48_000_000_000,
        "wired_gib_after": 52.0,
        "free_gib_after": 10.0,
    }


class TierAHarmEvalTests(unittest.TestCase):
    def test_exact_mcnemar_values(self):
        self.assertEqual(ta.exact_mcnemar_two_sided(0, 0), 1.0)
        self.assertEqual(ta.exact_mcnemar_two_sided(2, 2), 1.0)
        self.assertAlmostEqual(ta.exact_mcnemar_two_sided(6, 0), 2 / 64, places=5)
        self.assertLess(ta.exact_mcnemar_two_sided(8, 0), 0.01)

    def test_native_parse_harms_equiv_duplicate_key_divergence(self):
        # Duplicate F1: strict parser keeps first occurrence and marks batch unusable;
        # Tempest native parse_harms applies in order (last-write-wins), catching divergence!
        raw = json.dumps({
            "findings": [
                {"key": "F1", "harm": "serious", "reach": "ordinary", "because": "First reason."},
                {"key": "F1", "harm": "limited", "reach": "ordinary", "because": "Second reason."},
            ]
        })
        strict = bm.parse_harm_response(raw, ["F1"])
        native = ta.parse_harms_tempest_native_equiv(raw)
        self.assertFalse(strict["usable"])
        self.assertEqual(strict["duplicate_keys"], ["F1"])
        self.assertEqual(strict["ratings"]["F1"], "serious")
        self.assertTrue(native["ok"])
        self.assertEqual(native["ratings"]["F1"], "limited")
        self.assertNotEqual(strict["ratings"]["F1"], native["ratings"]["F1"])

    def test_score_cohort_pass_and_tier_a_gates(self):
        cohort_info = {
            "cohort_id": "F1_synth",
            "cohort_group": "fresh_pr_haiku_ready",
            "mode": "exact",
            "cases": ["review-001"],
            "distinct_prs": [100],
            "total_batches": 1,
            "total_items": 4,
            "items": {
                "review-001/F1": {"cohort_id": "F1_synth", "case_id": "review-001", "pr": 100, "pr_novelty": "fresh_pr", "finding_id": "F1", "tier": "ask", "haiku_harm": "serious"},
                "review-001/F2": {"cohort_id": "F1_synth", "case_id": "review-001", "pr": 100, "pr_novelty": "fresh_pr", "finding_id": "F2", "tier": "ask", "haiku_harm": "limited"},
                "review-001/F3": {"cohort_id": "F1_synth", "case_id": "review-001", "pr": 100, "pr_novelty": "fresh_pr", "finding_id": "F3", "tier": "ask", "haiku_harm": "limited"},
                "review-001/F4": {"cohort_id": "F1_synth", "case_id": "review-001", "pr": 100, "pr_novelty": "fresh_pr", "finding_id": "F4", "tier": "follow_up", "haiku_harm": "serious"},
            },
            "ask_tie_orders": {
                "review-001": [
                    {"key": "review-001/F1", "finding_id": "F1", "haiku_harm": "serious"},
                    {"key": "review-001/F2", "finding_id": "F2", "haiku_harm": "limited"},
                    {"key": "review-001/F3", "finding_id": "F3", "haiku_harm": "limited"},
                ]
            },
        }
        good_json = json.dumps({
            "findings": [
                {"key": "K1", "harm": "serious", "reach": "ordinary", "because": "Credential reaches log."},
                {"key": "K2", "harm": "limited", "reach": "ordinary", "because": "Visible error banner."},
                {"key": "K3", "harm": "limited", "reach": "unusual", "because": "Minor formatting glitch."},
                {"key": "K4", "harm": "serious", "reach": "ordinary", "because": "Job silently skipped."},
            ]
        })
        pairs = [("K1", "F1"), ("K2", "F2"), ("K3", "F3"), ("K4", "F4")]
        keys = [k for k, _ in pairs]
        rec = {
            "id": "F1_synth__review-001-b0",
            "case": "review-001",
            "pr": 100,
            "pairs": pairs,
            "http_error": None,
            "parsed": bm.parse_harm_response(good_json, keys),
            "native_parse": ta.parse_harms_tempest_native_equiv(good_json),
            "telemetry": _synth_tel(wall_ms=1500, rtok=0),
        }
        p1 = ta.score_cohort_pass([rec], cohort_info, reasoning_expected_zero=True)
        self.assertEqual(p1["agreement_rate_vs_haiku"], 1.0)
        self.assertEqual(p1["haiku_serious_retention_rate"], 1.0)
        self.assertEqual(p1["top3_ask_vs_haiku"]["top3_recall_vs_haiku"], 1.0)
        self.assertEqual(p1["automated_checks"]["native_parse_harms_mismatches"], [])

        rep = ta.compute_repeat_stability(p1, p1)
        self.assertEqual(rep["self_agreement_rate"], 1.0)

        agg = ta.aggregate_cohort_group([p1], [rep])
        gates = ta.evaluate_tier_a_gates(agg, agg, bm.summarize_telemetry([rec["telemetry"]]))
        self.assertTrue(gates["tier_a_overall_pass"])
        self.assertEqual(gates["tier_b_promotion_status"], "BLOCKED_MISSING_GROUND_TRUTH_AND_FRESH_PR_COVERAGE")

        # Now inject a finding-ID reference leak in 'because' and confirm Tier A hard contract gate fails!
        bad_json = json.dumps({
            "findings": [
                {"key": "K1", "harm": "serious", "reach": "ordinary", "because": "Same issue as F2 credential leak."},
                {"key": "K2", "harm": "limited", "reach": "ordinary", "because": "Visible error banner."},
                {"key": "K3", "harm": "limited", "reach": "unusual", "because": "Minor formatting glitch."},
                {"key": "K4", "harm": "serious", "reach": "ordinary", "because": "Job silently skipped."},
            ]
        })
        rec_bad = dict(rec, parsed=bm.parse_harm_response(bad_json, keys), native_parse=ta.parse_harms_tempest_native_equiv(bad_json))
        p_bad = ta.score_cohort_pass([rec_bad], cohort_info, reasoning_expected_zero=True)
        self.assertEqual(p_bad["automated_checks"]["id_reference_findings"], ["review-001/F1"])
        agg_bad = ta.aggregate_cohort_group([p_bad], [rep])
        gates_bad = ta.evaluate_tier_a_gates(agg_bad, agg_bad, bm.summarize_telemetry([rec_bad["telemetry"]]))
        self.assertFalse(gates_bad["all_hard_contract_pass"])
        self.assertFalse(gates_bad["tier_a_overall_pass"])

    def test_extract_call_content_chat_completion_shape(self):
        call = {
            "wall_ms": 100.0,
            "error": None,
            "response": {"choices": [{"message": {"content": '{"findings":[]}'}}]},
        }
        self.assertEqual(ta.extract_call_content(call), '{"findings":[]}')
        self.assertIsNone(ta.extract_call_content({"response": None}))

    def test_load_cohort_jobs_exact_and_reconstructed(self):
        with tempfile.TemporaryDirectory() as td:
            rdir = Path(td)
            cases = {
                "review-001": {
                    "id": "review-001", "split": "dev", "source": "pr #10 review round-1 @ deadbeef",
                    "base": "11111111", "head": "22222222", "input": {"prompt": "p1"}, "defects": [],
                }
            }
            reg = hca.build_pr_registry(cases, set())
            (rdir / "review-001.1.json").write_text(json.dumps({
                "harmStage": {
                    "batchSize": 8,
                    "inputs": [
                        {"inputKey": "F9", "findingId": "F2", "batch": 0, "answered": True},
                        {"inputKey": "F4", "findingId": "F3", "batch": 0, "answered": True},
                    ],
                },
                "findings": [
                    {"id": "F1", "tier": "fix", "severity": "major", "corroborated": True, "grounded": True, "file": "a.ts", "line": 1, "title": "t1", "failureScenario": "s1", "check": {"why": "w1", "harm": "unrated"}},
                    {"id": "F2", "tier": "ask", "severity": "major", "corroborated": False, "grounded": True, "file": "a.ts", "line": 10, "title": "t2", "failureScenario": "s2", "check": {"why": "w2", "harm": "serious"}},
                    {"id": "F3", "tier": "follow_up", "severity": "major", "corroborated": False, "grounded": True, "file": "b.ts", "line": 20, "title": "t3", "failureScenario": "s3", "check": {"why": "w3", "harm": "limited"}},
                ],
            }))
            jobs_ex, info_ex = ta.load_cohort_jobs(
                "F1_ex", {"cohort_group": "fresh", "mode": "exact", "reports_dir": rdir, "cases": ("review-001",)}, cases, reg["cases"]
            )
            self.assertEqual(len(jobs_ex), 1)
            self.assertEqual(jobs_ex[0]["pairs"], [("F9", "F2"), ("F4", "F3")])
            self.assertEqual(info_ex["total_items"], 2)

            jobs_rec, info_rec = ta.load_cohort_jobs(
                "F1_rec", {"cohort_group": "fresh", "mode": "reconstructed", "reports_dir": rdir, "cases": ("review-001",)}, cases, reg["cases"]
            )
            self.assertEqual(len(jobs_rec), 1)
            self.assertEqual(jobs_rec[0]["pairs"], [("F2", "F2"), ("F3", "F3")])
            self.assertEqual(info_rec["total_items"], 2)


if __name__ == "__main__":
    unittest.main()

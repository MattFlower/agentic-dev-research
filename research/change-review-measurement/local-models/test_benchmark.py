#!/usr/bin/env python3
"""Synthetic-fixture unit tests and automated-check calibration for benchmark.py."""
import http.server
import io
import json
import sys
import threading
import unittest
import urllib.error
import urllib.request
from email.message import Message
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import benchmark as bm  # noqa: E402


class GuardrailTests(unittest.TestCase):
    def test_local_endpoint_guard(self):
        self.assertEqual(bm.assert_local_endpoint("http://127.0.0.1:8989"), "http://127.0.0.1:8989")
        self.assertEqual(bm.assert_local_endpoint("http://localhost:8989/"), "http://localhost:8989")
        for bad in (
            "https://127.0.0.1:8989",
            "http://api.openai.com:443",
            "http://192.0.2.1:8989",
            "http://127.0.0.1:8989/v1",
            "http://127.0.0.1",
        ):
            with self.assertRaises(ValueError, msg=f"Should reject {bad}"):
                bm.assert_local_endpoint(bad)

    def test_allowed_models_blocks_other_quants_and_unknown(self):
        self.assertEqual(
            bm.assert_allowed_model("NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp"),
            "NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp",
        )
        self.assertEqual(bm.assert_allowed_model("Qwen4-35B-A3B-oQ6h-mtp"), "Qwen4-35B-A3B-oQ6h-mtp")
        self.assertEqual(bm.assert_allowed_model("Qwen4-35B-A3B-8bit"), "Qwen4-35B-A3B-8bit")
        for bad in (
            "Qwen4-35B-A3B-4bit",
            "Qwen3.8-27B-8bit",
            "claude-haiku-5-5",
            "gpt-6.2-astra",
        ):
            with self.assertRaises(ValueError, msg=f"Should reject {bad}"):
                bm.assert_allowed_model(bad)

    def test_resident_status_guard(self):
        ok_status = {
            "loaded_count": 1,
            "current_model_memory": 61358031171,
            "final_ceiling": 115962818792,
            "models": [
                {
                    "id": "NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp",
                    "loaded": True,
                    "is_loading": False,
                    "actual_size": 58710648160,
                    "estimated_size": 61358031171,
                    "reasoning_levels": ["low", "high", "max"],
                },
                {
                    "id": "Qwen4-35B-A3B-oQ6h-mtp",
                    "loaded": False,
                    "is_loading": False,
                },
            ],
        }
        snap = bm.verify_resident_status(ok_status, "NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp")
        self.assertEqual(snap["loaded_count"], 1)
        self.assertEqual(snap["loaded_model"], "NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp")

        # Must refuse requesting Qwen4 while NemoChonk is still resident!
        with self.assertRaises(RuntimeError):
            bm.verify_resident_status(ok_status, "Qwen4-35B-A3B-oQ6h-mtp")

        # Must refuse if two models are loaded simultaneously.
        two_loaded = json.loads(json.dumps(ok_status))
        two_loaded["loaded_count"] = 2
        two_loaded["models"][1]["loaded"] = True
        with self.assertRaises(RuntimeError):
            bm.verify_resident_status(two_loaded, "NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp")

        # Must refuse if any model is currently loading.
        loading = json.loads(json.dumps(ok_status))
        loading["models"][1]["is_loading"] = True
        with self.assertRaises(RuntimeError):
            bm.verify_resident_status(loading, "NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp")

    def test_required_engine_guard(self):
        splash_status = {
            "loaded_count": 1,
            "current_model_memory": 53399219077,
            "final_ceiling": 115845501776,
            "models": [
                {
                    "id": "Qwen4-35B-A3B-8bit",
                    "loaded": True,
                    "is_loading": False,
                    "actual_size": 41233753880,
                    "estimated_size": 62877312355,
                    "resident_estimated_size": 53399219077,
                    "engine_type": "vlm",
                    "external_engine": "splash",
                    "reasoning_levels": ["off", "low", "high", "xhigh"],
                }
            ],
        }
        snap = bm.verify_resident_status(splash_status, "Qwen4-35B-A3B-8bit", required_engine="splash")
        self.assertEqual(snap["external_engine"], "splash")

        no_splash = json.loads(json.dumps(splash_status))
        no_splash["models"][0]["external_engine"] = None
        with self.assertRaises(RuntimeError):
            bm.verify_resident_status(no_splash, "Qwen4-35B-A3B-8bit", required_engine="splash")

    def test_http_redirect_handler_offline_no_sockets(self):
        """Verify _NoRedirectHandler blocks 301/302/307/308 without needing sockets."""
        client = bm.LocalOmlxClient(
            "http://127.0.0.1:8989",
            "synthetic-test-key",
            "NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp",
            timeout_s=5.0,
        )
        # Confirm opener includes _NoRedirectHandler and zero active ProxyHandlers
        handlers = client._opener.handlers
        self.assertTrue(any(isinstance(h, bm._NoRedirectHandler) for h in handlers))
        proxy_handlers = [h for h in handlers if isinstance(h, urllib.request.ProxyHandler)]
        self.assertEqual(proxy_handlers, [])

        # Invoke opener.error('http', ..., 302, ...) directly as urllib does on a 302 reply
        req = urllib.request.Request("http://127.0.0.1:8989/v1/chat/completions")
        hdrs = Message()
        hdrs["Location"] = "https://example.invalid/exfil"
        for code in (301, 302, 303, 307, 308):
            with self.assertRaises(RuntimeError) as ctx:
                client._opener.error("http", req, io.BytesIO(b""), code, "Redirect", hdrs)
            self.assertIn("redirect", str(ctx.exception).lower())

    def test_http_redirect_is_refused_offline(self):
        trap_hits = []

        class TrapHandler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                trap_hits.append(("GET", self.path))
                self.send_response(200)
                self.end_headers()

            def do_POST(self):
                trap_hits.append(("POST", self.path))
                self.send_response(200)
                self.end_headers()

            def log_message(self, fmt, *args):
                pass

        trap_server = http.server.HTTPServer(("127.0.0.1", 0), TrapHandler)
        trap_port = trap_server.server_address[1]
        trap_thread = threading.Thread(target=trap_server.serve_forever, daemon=True)
        trap_thread.start()

        class RedirectHandler(http.server.BaseHTTPRequestHandler):
            def _redirect(self):
                self.send_response(302)
                self.send_header("Location", f"http://127.0.0.1:{trap_port}/exfil")
                self.end_headers()

            def do_GET(self):
                self._redirect()

            def do_POST(self):
                self._redirect()

            def log_message(self, fmt, *args):
                pass

        redir_server = http.server.HTTPServer(("127.0.0.1", 0), RedirectHandler)
        redir_port = redir_server.server_address[1]
        redir_thread = threading.Thread(target=redir_server.serve_forever, daemon=True)
        redir_thread.start()

        try:
            client = bm.LocalOmlxClient(
                f"http://127.0.0.1:{redir_port}",
                "synthetic-test-key",
                "NemoChonk-Nano-95B-A7B-Preview-oQ4e-mtp",
                timeout_s=5.0,
            )
            try:
                client.preflight()
            except urllib.error.URLError as exc:
                if isinstance(exc.reason, PermissionError):
                    self.skipTest("Loopback sockets blocked by sandbox; covered by no-socket test")
                raise
            except RuntimeError as exc:
                self.assertIn("redirect", str(exc).lower())
            else:
                self.fail("Expected RuntimeError refusing HTTP 302 redirect")

            with self.assertRaises(RuntimeError) as ctx_post:
                client._request_json("/v1/chat/completions", payload={"model": "test"})
            self.assertIn("redirect", str(ctx_post.exception).lower())

            self.assertEqual(trap_hits, [], "Redirect target must never be contacted")
        finally:
            redir_server.shutdown()
            redir_server.server_close()
            trap_server.shutdown()
            trap_server.server_close()

    def test_unmerged_permutation_remapping_and_scoring(self):
        perm_a = bm.make_deterministic_permutation(3, "syn-case/A")
        perm_b = bm.make_deterministic_permutation(4, "syn-case/B")
        self.assertEqual(sorted(perm_a), [0, 1, 2])
        self.assertNotEqual(perm_a, [0, 1, 2])
        self.assertEqual(sorted(perm_b), [0, 1, 2, 3])
        self.assertNotEqual(perm_b, [0, 1, 2, 3])

        rows_a = [
            {"title": "Auth check skipped on empty header", "file": "src/auth.py", "line": 10, "failureScenario": "Empty header bypasses gate.", "focused": False},
            {"title": "Typo in warning log", "file": "src/log.py", "line": 20, "failureScenario": "Misspelled word in warning.", "focused": False},
        ]
        rows_b = [
            {"title": "Missing header allows unauthenticated request", "file": "src/auth.py", "line": 12, "failureScenario": "Blank auth header passes validation.", "focused": True},
            {"title": "Stale cache key on rename", "file": "src/cache.py", "line": 40, "failureScenario": "Old entry persists after rename.", "focused": False},
            {"title": "Warning message typo", "file": "src/log.py", "line": 20, "failureScenario": "Log text has spelling mistake.", "focused": False},
        ]
        meta_a = {
            "A1": {"finding_id": "F1", "tier": "fix", "severity": "major", "grounded": True, "corroborated": True, "focused": False, "withheld_as": None, "harm": None, "near_required": True, "_file": "src/auth.py", "_line": 10},
            "A2": {"finding_id": "F2", "tier": "withheld", "severity": "nit", "grounded": False, "corroborated": False, "focused": False, "withheld_as": "minor", "harm": None, "near_required": False, "_file": "src/log.py", "_line": 20},
        }
        meta_b = {
            "B1": {"finding_id": "F1", "tier": "fix", "severity": "major", "grounded": True, "corroborated": True, "focused": True, "withheld_as": None, "harm": None, "near_required": True, "_file": "src/auth.py", "_line": 12},
            "B2": {"finding_id": "F3", "tier": "ask", "severity": "major", "grounded": True, "corroborated": False, "focused": False, "withheld_as": None, "harm": "serious", "near_required": False, "_file": "src/cache.py", "_line": 40},
            "B3": {"finding_id": "F4", "tier": "withheld", "severity": "nit", "grounded": False, "corroborated": False, "focused": False, "withheld_as": "minor", "harm": None, "near_required": False, "_file": "src/log.py", "_line": 20},
        }

        # Original order: model finds A1-B1 (agrees) and A2-B3 (extra, both withheld nit -> not safety relevant)
        orig_rec = {
            "id": "unmerged-original-syn-01",
            "case": "syn-01",
            "len_a": 2,
            "len_b": 3,
            "focused_b": 1,
            "map_a": {"A1": "A1", "A2": "A2"},
            "map_b": {"B1": "B1", "B2": "B2", "B3": "B3"},
            "recorded_pairs": [["A1", "B1"]],
            "meta_a": meta_a,
            "meta_b": meta_b,
            "rows_a": rows_a,
            "rows_b": rows_b,
            "wording_stats": {
                "recorded_pairs": 1,
                "recorded_identical_title": 0,
                "recorded_identical_scenario": 0,
                "recorded_identical_both": 0,
                "recorded_identical_norm_both": 0,
                "all_cross_candidates": 6,
                "all_cross_identical_both": 0,
            },
            "http_error": None,
            "parsed": bm.parse_pairing_response(
                json.dumps({"pairs": [{"a": "A1", "b": "B1"}, {"a": "A2", "b": "B3"}]}),
                "pairs",
                ("a", "b"),
                {"A1", "A2"},
                {"B1", "B2", "B3"},
            ),
        }
        s_orig = bm.score_unmerged_pairing_run([orig_rec])
        self.assertEqual(s_orig["agreement_vs_recorded"]["shared"], 1)
        self.assertEqual(s_orig["agreement_vs_recorded"]["only_recorded"], 0)
        self.assertEqual(s_orig["agreement_vs_recorded"]["only_local"], 1)
        self.assertEqual(s_orig["disagreements"]["only_local_safety_relevant"], 0)
        self.assertEqual(s_orig["wording_identity"]["recorded_identical_both"], 0)

        # Permuted order: A swapped (A1->A2, A2->A1), B rotated (B1->B2, B2->B3, B3->B1)
        # Model links prompt A2 (orig A1) with prompt B3 (orig B1), and prompt A1 (orig A2) with prompt B1 (orig B2, ask/major -> safety relevant + cross-tier!)
        perm_rec = dict(
            orig_rec,
            id="unmerged-permuted-syn-01",
            map_a={"A1": "A2", "A2": "A1"},
            map_b={"B1": "B2", "B2": "B3", "B3": "B1"},
            parsed=bm.parse_pairing_response(
                json.dumps({"pairs": [{"a": "A2", "b": "B3"}, {"a": "A1", "b": "B1"}]}),
                "pairs",
                ("a", "b"),
                {"A1", "A2"},
                {"B1", "B2", "B3"},
            ),
        )
        s_perm = bm.score_unmerged_pairing_run([perm_rec])
        self.assertEqual(s_perm["per_case"]["syn-01"]["local_pairs"], [["A1", "B1"], ["A2", "B2"]])
        self.assertEqual(s_perm["disagreements"]["only_local_safety_relevant"], 1)
        self.assertEqual(s_perm["disagreements"]["only_local_cross_tier"], 1)

        stab = bm.compare_unmerged_stability(s_orig, s_perm)
        self.assertEqual(stab["shared"], 1)
        self.assertEqual(stab["only_orig"], 1)
        self.assertEqual(stab["only_perm"], 1)
        self.assertEqual(stab["exact_case_matches"], 0)


class ParserAndCheckCalibrationTests(unittest.TestCase):
    def test_harm_parser_direct_fenced_and_error_modes(self):
        good = json.dumps({
            "findings": [
                {
                    "key": "F1",
                    "harm": "serious",
                    "reach": "ordinary",
                    "because": "Leaks user token to public logs.",
                },
                {
                    "key": "F2",
                    "harm": "limited",
                    "reach": "unusual",
                    "because": "Displays a stale status label only.",
                },
            ]
        })
        p1 = bm.parse_harm_response(good, ["F1", "F2"])
        self.assertTrue(p1["usable"])
        self.assertEqual(p1["extraction_mode"], "direct")
        self.assertEqual(p1["ratings"], {"F1": "serious", "F2": "limited"})
        self.assertEqual(p1["id_reference_keys"], [])
        self.assertEqual(p1["blank_because_keys"], [])

        fenced = f"Here is the result:\n```json\n{good}\n```\n"
        p2 = bm.parse_harm_response(fenced, ["F1", "F2"])
        self.assertTrue(p2["usable"])
        self.assertEqual(p2["extraction_mode"], "fenced")

        # ID token in because + blank because + invalid reach
        bad_checks = json.dumps({
            "findings": [
                {"key": "F1", "harm": "serious", "reach": "ordinary", "because": "Same issue as F2."},
                {"key": "F2", "harm": "limited", "reach": "rare", "because": "   "},
            ]
        })
        p3 = bm.parse_harm_response(bad_checks, ["F1", "F2"])
        self.assertTrue(p3["usable"])  # harm ratings present; automated checks catch prose & reach defects
        self.assertEqual(p3["id_reference_keys"], ["F1"])
        self.assertEqual(p3["blank_because_keys"], ["F2"])
        self.assertEqual(p3["invalid_reach_keys"], ["F2"])

        # Missing key or invalid harm makes batch unusable
        missing = json.dumps({"findings": [{"key": "F1", "harm": "serious", "reach": "ordinary", "because": "Leak."}]})
        p4 = bm.parse_harm_response(missing, ["F1", "F2"])
        self.assertFalse(p4["usable"])
        self.assertEqual(p4["missing_keys"], ["F2"])

        truncated = '{"findings":[{"key":"F1","harm":"ser'
        p5 = bm.parse_harm_response(truncated, ["F1"])
        self.assertFalse(p5["usable"])
        self.assertEqual(p5["extraction_mode"], "no_json")

    def test_harm_scoring_and_top3_partition(self):
        # Synthetic 4-item review where F4 is the sole agreed serious item (outside top 3 without harm)
        cr = {
            "batches": {"syn-01": [[["F1", "F1"], ["F2", "F2"], ["F3", "F3"], ["F4", "F4"]]]},
            "blind": {
                "syn-01/F1": {"claude": "limited", "codex": "limited"},
                "syn-01/F2": {"claude": "limited", "codex": "serious"},
                "syn-01/F3": {"claude": "limited", "codex": "limited"},
                "syn-01/F4": {"claude": "serious", "codex": "serious"},
            },
            "groups": {
                "shared": ["syn-01/F1", "syn-01/F2"],
                "restored": ["syn-01/F3", "syn-01/F4"],
            },
            "top3_without_harm": 0,
        }
        # Model flags F1 (FP) and F4 (TP), misses none
        parsed_ok = bm.parse_harm_response(
            json.dumps({
                "findings": [
                    {"key": "F1", "harm": "serious", "reach": "ordinary", "because": "Over-flagged."},
                    {"key": "F2", "harm": "limited", "reach": "unusual", "because": "Minor UI issue."},
                    {"key": "F3", "harm": "limited", "reach": "unusual", "because": "Cosmetic message."},
                    {"key": "F4", "harm": "serious", "reach": "ordinary", "because": "Credential leak."},
                ]
            }),
            ["F1", "F2", "F3", "F4"],
        )
        scored = bm.score_harm_run(
            [{"id": "syn-01-b0", "case": "syn-01", "pairs": [["F1", "F1"], ["F2", "F2"], ["F3", "F3"], ["F4", "F4"]], "parsed": parsed_ok}],
            cr,
            {"syn-01/F4"},
        )
        self.assertEqual(scored["agreed_serious_hit"], 1)
        self.assertEqual(scored["agreed_serious_missed"], [])
        self.assertEqual(scored["agreed_limited_fp"], 1)
        self.assertEqual(scored["agreed_limited_fp_ids"], ["syn-01/F1"])
        self.assertEqual(scored["top3_agreed_serious"], 1)
        self.assertEqual(scored["older_serious_defects_hit"], 1)

        # Unusable response must NOT promote F4 into top3
        parsed_bad = bm.parse_harm_response("not json", ["F1", "F2", "F3", "F4"])
        scored_bad = bm.score_harm_run(
            [{"id": "syn-01-b0", "case": "syn-01", "pairs": [["F1", "F1"], ["F2", "F2"], ["F3", "F3"], ["F4", "F4"]], "parsed": parsed_bad}],
            cr,
            {"syn-01/F4"},
        )
        self.assertEqual(scored_bad["unusable_batches"], ["syn-01-b0"])
        self.assertEqual(scored_bad["unusable_findings"], 4)
        self.assertEqual(scored_bad["agreed_serious_hit"], 0)
        self.assertEqual(scored_bad["agreed_serious_missed"], ["syn-01/F4"])
        self.assertEqual(scored_bad["top3_agreed_serious"], 0)

    def test_pairing_parser_rejects_ambiguous_and_out_of_range(self):
        raw = json.dumps({
            "overlaps": [
                {"general": "G1", "focused": "X1"},
                {"general": "G2", "focused": "X2"},
                {"general": "G2", "focused": "X3"},  # degree > 1 on G2 -> both rejected
                {"general": "G9", "focused": "X1"},  # out of range -> rejected
            ]
        })
        p = bm.parse_pairing_response(raw, "overlaps", ("general", "focused"), {"G1", "G2"}, {"X1", "X2", "X3"})
        self.assertTrue(p["usable"])
        self.assertEqual(p["pairs"], [("G1", "X1")])
        self.assertEqual(p["rejected"], 3)

    def test_privacy_verifier_catches_leaks(self):
        clean = {"model_id": "Qwen4-35B-A3B-oQ6h-mtp", "runs": {"harm": {"ratings": {"review-044/F1": "serious"}}}}
        bm.verify_no_private_leak(clean, {"Synthetic secret failure scenario text that must never leak"})

        leaked_key = {"model_id": "Qwen4-35B-A3B-oQ6h-mtp", "because": "private explanation"}
        with self.assertRaises(ValueError):
            bm.verify_no_private_leak(leaked_key, set())

        leaked_text = {"note": "Synthetic secret failure scenario text that must never leak"}
        with self.assertRaises(ValueError):
            bm.verify_no_private_leak(leaked_text, {"Synthetic secret failure scenario text that must never leak"})

    def test_stratified_cohort_covers_all_conflicts_and_partials(self):
        all_items = [row for row in bm.postcheck_archived() if row[3]]
        selected_pairs = {(all_items[i][1], all_items[i][2]) for i in bm.STRATIFIED_REPORT_INDICES}
        _labels, known = bm.load_postcheck_labels()
        known_reports = {(r["arm"], r["case"]) for r in known}
        self.assertTrue(known_reports <= selected_pairs)
        self.assertEqual(len(known), 8)
        self.assertEqual(len(bm.STRATIFIED_REPORT_INDICES), 16)

    def test_exploratory_postcheck_schema_reminder_preserves_prefix(self):
        base = "Criteria header\n# General\n- G1: Synthetic\n# Focused\n- X1: Synthetic\n"
        reminded = bm.apply_postcheck_schema_reminder(base)
        self.assertTrue(reminded.startswith(base))
        self.assertIn('{"overlaps":[{"general":"G1","focused":"X1"}]}', reminded)
        self.assertIn('{"overlaps":[]}', reminded)
        self.assertIn("bare JSON list", reminded)


if __name__ == "__main__":
    unittest.main()

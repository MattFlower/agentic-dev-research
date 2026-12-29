#!/usr/bin/env python3
"""Synthetic-fixture unit tests for direct_splash_harm_eval.py."""
import unittest

import direct_splash_harm_eval as ds


class DirectSplashGuardTests(unittest.TestCase):
    def test_verify_omlx_unloaded_blocks_loaded_or_loading(self):
        ok = ds.verify_omlx_unloaded({"loaded_count": 0, "current_model_memory": 0, "models": [{"id": "m1", "loaded": False, "is_loading": False}]})
        self.assertEqual(ok["omlx_loaded_count"], 0)
        with self.assertRaises(RuntimeError):
            ds.verify_omlx_unloaded({"loaded_count": 1, "models": [{"id": "m1", "loaded": True, "is_loading": False}]})
        with self.assertRaises(RuntimeError):
            ds.verify_omlx_unloaded({"loaded_count": 0, "models": [{"id": "m1", "loaded": False, "is_loading": True}]})

    def test_verify_splash_sole_model_enforces_exact_match(self):
        m = "meta-models/Muse-Glimmer-1.5-30B-GGUF:INT4-Q4_K"
        snap = ds.verify_splash_sole_model({"data": [{"id": m}]}, m)
        self.assertEqual(snap["splash_served_model"], m)
        with self.assertRaises(RuntimeError):
            ds.verify_splash_sole_model({"data": [{"id": m}, {"id": "other"}]}, m)
        with self.assertRaises(RuntimeError):
            ds.verify_splash_sole_model({"data": [{"id": "other"}]}, m)

    def test_client_refuses_non_loopback_and_unlisted_models(self):
        m = "meta-models/Muse-Glimmer-1.5-30B-GGUF:INT4-Q4_K"
        with self.assertRaises(ValueError):
            ds.DirectSplashClient("http://example.com:8000", m)
        with self.assertRaises(ValueError):
            ds.DirectSplashClient("http://127.0.0.1:8000", "unknown-cloud-model")

    def test_extract_splash_telemetry_detects_think_tags(self):
        call = {
            "wall_ms": 1000.0,
            "error": None,
            "mem_before": {},
            "mem_after": {},
            "response": {
                "choices": [{"finish_reason": "stop", "message": {"content": "<think>plan</think>{\"ok\":true}"}}],
                "usage": {"prompt_tokens": 10, "completion_tokens": 20},
            },
        }
        tel = ds.extract_splash_telemetry(call)
        self.assertTrue(tel["think_tag_detected"])
        self.assertEqual(tel["think_tag_chars"], len("<think>plan</think>"))
        self.assertEqual(tel["approx_end_to_end_tps"], 20.0)


if __name__ == "__main__":
    unittest.main()

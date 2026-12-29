#!/usr/bin/env python3
"""Unit tests for basalt_eval.py."""
import unittest

import basalt_eval as be


class BasaltEvalTests(unittest.TestCase):
    def test_assert_basalt_endpoint_guards(self):
        be.assert_basalt_endpoint("http://twilight:8080")
        with self.assertRaises(ValueError):
            be.assert_basalt_endpoint("https://example.com")
        with self.assertRaises(ValueError):
            be.assert_basalt_endpoint("http://user:pass@twilight:8080")

    def test_extract_and_summarize_basalt_telemetry(self):
        call = {
            "wall_ms": 500.0,
            "error": None,
            "response": {
                "model": "ckpt",
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {"content": "{}", "reasoning_content": "abcde"},
                    }
                ],
                "usage": {
                    "prompt_tokens": 1000,
                    "completion_tokens": 250,
                    "prompt_tokens_details": {"cached_tokens": 400},
                    "completion_tokens_details": {"reasoning_tokens": 200},
                },
                "timings": {
                    "prompt_ms": 50.0,
                    "predicted_ms": 400.0,
                    "prompt_per_second": 20000.0,
                    "predicted_per_second": 625.0,
                    "draft_n": 100,
                    "draft_n_accepted": 75,
                },
            },
        }
        tel = be.extract_basalt_telemetry(call)
        self.assertEqual(tel["reasoning_tokens"], 200)
        self.assertEqual(tel["visible_tokens"], 50)
        self.assertEqual(tel["cached_tokens"], 400)
        self.assertEqual(tel["reasoning_chars"], 5)
        self.assertEqual(tel["generation_tps"], 625.0)

        s = be.summarize_basalt_telemetry([tel])
        self.assertEqual(s["calls"], 1)
        self.assertEqual(s["total_reasoning_tokens"], 200)
        self.assertEqual(s["draft_accept_rate"], 0.75)
        self.assertEqual(s["median_prompt_tps"], 20000.0)

    def test_verify_quote_in_prompt(self):
        import stage_check_eval as sce

        prompt = (
            f"{sce.CHECK_HEADER}"
            "The request the change was made for:\n\n"
            "> Preserve legacy fallback behavior when flag is absent.\n\n"
            f"{sce.CHECK_BODY}\n"
            "Base-to-head diffs and numbered code excerpts:\n\n"
            "  42: // intentionally skip null check for trusted caller\n"
            f"{sce.CHECK_OUTPUT}"
        )
        self.assertTrue(be.verify_quote_in_prompt("Preserve legacy fallback behavior", "request", prompt))
        self.assertTrue(be.verify_quote_in_prompt("intentionally skip null check for trusted caller", "a.ts:42", prompt))
        self.assertFalse(be.verify_quote_in_prompt("not present anywhere in prompt text", "a.ts:42", prompt))


if __name__ == "__main__":
    unittest.main()

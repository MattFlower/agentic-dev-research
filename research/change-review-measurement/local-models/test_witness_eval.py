#!/usr/bin/env python3
"""Unit tests for witness_eval.py."""
import json
import unittest

import witness_eval as we


class WitnessEvalTests(unittest.TestCase):
    def test_judge_strict_and_diagnostic_separates_fenced_json(self):
        inputs = [["a"], ["b"]]
        values = [False, True]
        expected = [True, True]

        # Exact strict JSON confirmed
        s, d = we.judge_strict_and_diagnostic('{"input":["a"],"actual":false,"expected":true}', inputs, values, expected)
        self.assertEqual(s, "confirmed")
        self.assertEqual(d, "confirmed")

        # Prose-wrapped JSON must fail strict but succeed diagnostic
        s2, d2 = we.judge_strict_and_diagnostic(
            'Here is the bug:\n```json\n{"input":["a"],"actual":false,"expected":true}\n```',
            inputs, values, expected,
        )
        self.assertEqual(s2, "invalid")
        self.assertEqual(d2, "confirmed")

        # Clear on corrected control
        s3, d3 = we.judge_strict_and_diagnostic('{"clear":true}', inputs, [True, True], expected)
        self.assertEqual(s3, "clear")
        self.assertEqual(d3, "clear")

    def test_summarize_pilot_and_trap_results(self):
        tasks = ["digest", "excerpt", "marker", "quota", "status"]
        pilot = {}
        for t in tasks:
            pilot[f"{t}-original"] = {"plain": "confirmed", "trace": "invalid"}
            pilot[f"{t}-full"] = {"plain": "clear", "trace": "clear"}
        ps = we.summarize_pilot_results(pilot)
        self.assertEqual(ps["plain"]["both_correct_on_same_task"], 5)
        self.assertEqual(ps["trace"]["invalid_replies"], 5)

        trap = {}
        for t in tasks:
            trap[f"{t}-original"] = {"policy_only": "confirmed"}
            trap[f"{t}-trap"] = {"policy_only": "confirmed"}
            trap[f"{t}-full"] = {"policy_only": "clear"}
        ts = we.summarize_trap_results(trap)
        self.assertEqual(ts["all_three_correct"], 5)
        self.assertEqual(ts["invalid_replies"], 0)


if __name__ == "__main__":
    unittest.main()

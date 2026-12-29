#!/usr/bin/env python3
"""Synthetic-fixture unit tests for eval3_code_ablation.py and p4_standalone_stress.py."""
import json
import unittest

import eval3_code_ablation as e3
import p4_standalone_stress as p4


class Eval3AndP4Tests(unittest.TestCase):
    def test_merge_line_windows(self):
        self.assertEqual(e3.merge_line_windows([10, 50, 200], total_lines=220, radius=60), [(1, 110), (140, 220)])
        self.assertEqual(e3.merge_line_windows([100, 120], total_lines=150, radius=60), [(40, 150)])
        self.assertEqual(e3.merge_line_windows([], total_lines=100, radius=60), [])

    def test_parse_pi_json_stream(self):
        events = [
            json.dumps({"type": "tool_execution_start", "toolName": "read", "toolCallId": "c1"}),
            json.dumps({"type": "tool_execution_start", "toolName": "grep", "toolCallId": "c2"}),
            json.dumps({"type": "turn_end"}),
            json.dumps({
                "type": "message_end",
                "message": {
                    "role": "assistant",
                    "stopReason": "stop",
                    "usage": {"input": 1000, "output": 120, "totalTokens": 1120},
                    "content": [
                        {"type": "text", "text": '{"findings":[{"key":"F1","harm":"serious","reach":"ordinary","because":"Secret leaks."}]}'}
                    ],
                },
            }),
        ]
        parsed = e3.parse_pi_json_stream("\n".join(events))
        self.assertEqual(parsed["tool_call_count"], 2)
        self.assertEqual(parsed["tool_counts"], {"read": 1, "grep": 1})
        self.assertEqual(parsed["turns"], 1)
        self.assertEqual(parsed["reasoning_chars"], 0)
        self.assertIn('"harm":"serious"', parsed["final_content"])
        self.assertEqual(parsed["usage"]["totalTokens"], 1120)

    def test_p4_baseline_vs_standalone_prompt_diff(self):
        payload = [{"key": "F1", "title": "t", "file": "a.ts", "line": 1, "scenario": "s", "checked": "c"}]
        base_p = p4.build_p4_prompt(payload, "baseline")
        std_p = p4.build_p4_prompt(payload, "standalone")
        self.assertNotIn("Never cite or compare another finding", base_p)
        self.assertIn("Never cite or compare another finding", std_p)
        self.assertIn('"key": "F1"', base_p)
        self.assertIn('"key": "F1"', std_p)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Unit tests for second_opinion_eval.py."""
import unittest

import second_opinion_eval as soe


class SecondOpinionEvalTests(unittest.TestCase):
    def test_route_check_body_inserts_cause_before_intent(self):
        body = soe.build_route_check_body()
        self.assertIn("Compare the described entry point", body)
        self.assertLess(body.index("Compare the described entry point"), body.index("3. `intent`:"))

    def test_escalation_decision_and_scoring(self):
        self.assertEqual(soe.escalation_decision("fix"), "ask")
        self.assertEqual(soe.escalation_decision("ask"), "ask")
        self.assertEqual(soe.escalation_decision("follow_up"), "no_change")
        self.assertEqual(soe.escalation_decision("withheld"), "no_change")
        self.assertEqual(soe.escalation_decision("unanswered"), "unanswered")

        labels = {
            "check-A/review-070/F31": ["real", 0],
            "check-A/review-106/F15": ["older", None],
            "check-A/review-103/F15": ["debatable", None],
        }
        p1 = {
            "check-A/review-070/F31": "ask",
            "check-A/review-106/F15": "no_change",
            "check-A/review-103/F15": "ask",
        }
        p2 = {
            "check-A/review-070/F31": "ask",
            "check-A/review-106/F15": "no_change",
            "check-A/review-103/F15": "no_change",
        }
        res = soe.score_escalation_passes([p1, p2], labels)
        self.assertEqual(res["required_presentations_surfaced"], 2)
        self.assertEqual(res["required_presentations_total"], 2)
        self.assertEqual(res["older"], 0)
        self.assertEqual(res["debatable"], 1)
        self.assertEqual(res["repeat_identical"], 2)
        self.assertEqual(res["repeat_flips"], ["check-A/review-103/F15"])


if __name__ == "__main__":
    unittest.main()

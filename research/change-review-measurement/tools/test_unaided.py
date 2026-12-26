import json
import unittest

from unaided_checks import CHECKS, fixed, land_steps, ordered
from unaided_trial import DEFECTS, answer, judge, other_request, targets


def reply(**fields):
    return json.dumps(fields)


class Unaided(unittest.TestCase):
    def test_every_check_is_well_formed(self):
        self.assertEqual(set(CHECKS), set(DEFECTS))
        for name, check in CHECKS.items():
            with self.subTest(name):
                rows = check.inputs()
                self.assertEqual(len({tuple(r) for r in rows}), len(rows))
                self.assertTrue(all(type(v) is bool for v in check.expected()))
                self.assertEqual(set(check.interface()), {"inputs", "observable"})
                # A corrected version is either in the history or built from the defective one.
                self.assertEqual(check.corrected == check.defective, bool(check.fix))

    def test_a_confirmed_answer_must_match_both_results(self):
        # The chat defect: CN excluded, origin becomes CN while the message is queued, model still called.
        truth = [False if (a, b) == ("CN", "CN") and c == "before sending" else True
                 for a, b, c in CHECKS["chat"].inputs()]
        good = dict(input=["CN", "CN", "while queued"], actual=True, expected=False)
        self.assertEqual(judge(reply(**good), "chat", truth, "told"), "confirmed")
        self.assertEqual(judge(reply(**good | dict(actual=False, expected=True)), "chat", truth, "told"), "wrong")
        self.assertEqual(judge(reply(**good | dict(input=["CN", "US", "while queued"])), "chat", truth, "told"), "wrong")
        self.assertEqual(judge(reply(**good | dict(expected=True)), "chat", truth, "told"), "invalid")
        self.assertEqual(judge(reply(**good | dict(input=["CN", "while queued"])), "chat", truth, "told"), "invalid")
        self.assertEqual(judge(reply(**good | dict(actual="true")), "chat", truth, "told"), "invalid")

    def test_an_unaided_answer_must_name_a_saved_claim(self):
        truth = CHECKS["retry"].expected()[:]
        truth[0] = True
        good = dict(input=["none", "quick"], actual=True, expected=False)
        self.assertEqual(judge(reply(**good), "retry", truth, "unaided", {"F1"}), "invalid")
        self.assertEqual(judge(reply(claim="F9", **good), "retry", truth, "unaided", {"F1"}), "invalid")
        self.assertEqual(judge(reply(claim="F1", **good), "retry", truth, "unaided", {"F1"}), "confirmed")
        self.assertEqual(judge(reply(claim="F1", **good), "retry", truth, "guess"), "invalid")

    def test_abstentions_and_reply_formats(self):
        for word in ("none", "clear", "unknown"):
            self.assertEqual(judge(reply(**{word: True}), "retry", [False] * 6, "told"), word)
        self.assertEqual(answer("I traced it.\n\n`{\"clear\":true}`"), {"clear": True})
        self.assertEqual(answer("```json\n{\"clear\": true}\n```"), {"clear": True})
        self.assertIsNone(answer("Nothing is wrong."))
        self.assertEqual(judge("Nothing is wrong.", "retry", [False] * 6, "told"), "invalid")

    def test_observations_must_agree_in_both_orders(self):
        rows = [[r, i, i == 1] for r in (False, True) for i in range(2)]
        self.assertEqual(ordered(rows, 2), [False, True])
        for bad in (rows[:-1], rows + rows[:1], rows[:-1] + [[True, 1, False]], rows[:-1] + [[True, 1, 1]]):
            with self.assertRaises(ValueError):
                ordered(bad, 2)

    def test_placebo_claims_come_from_another_request(self):
        requests = {c.defective: c.request for c in CHECKS.values()}
        for name, check in CHECKS.items():
            self.assertNotEqual(requests[other_request(name, None)], check.request)

    def test_only_reviewed_versions_are_corrected_controls(self):
        for name, check in CHECKS.items():
            self.assertEqual("corrected" in dict(targets(name)), not check.fix)

    def test_moved_source_stops_the_run(self):
        self.assertEqual(fixed("a b", [("b", "c")]), "a c")
        for text in ("a", "b b"):
            with self.assertRaises(ValueError):
                fixed(text, [("b", "c")])
        with self.assertRaises(ValueError):
            land_steps("no such test")


if __name__ == "__main__":
    unittest.main()

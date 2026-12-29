from unittest import TestCase, main

from settle_judge import JUDGE, real, result
from settle_trial import outcome


def runs(head, base):
    return dict(head=dict(outcomes=head.split()), base=dict(outcomes=base.split()))


class SettleTests(TestCase):
    def test_outcome_of_one_run(self):
        line = lambda v: "noise\nREPRO " + v + "\n1 pass\n"
        self.assertEqual(outcome(line('{"observed":1,"correct":2}'), 0), "wrong")
        self.assertEqual(outcome(line('{"observed":{"a":[1]},"correct":{"a":[1]}}'), 0), "right")
        self.assertEqual(outcome(line('{"absent":"the setting"}'), 0), "absent")
        self.assertEqual(outcome(line('{"observed":1,"correct":2}') * 2, 0), "wrong")
        for text, code in ((line('{"observed":1,"correct":2}'), 1), ("1 pass", 0), (line('{"observed":1}'), 0), (line("{broken}"), 0),
                           (line('{"observed":1,"correct":2}') + line('{"observed":2,"correct":2}'), 0)):
            self.assertEqual(outcome(text, code), "broken")

    def test_result_needs_every_run_to_agree(self):
        self.assertEqual(result(runs("wrong wrong wrong", "right right right")), "reproduced")
        self.assertEqual(result(runs("wrong wrong wrong", "absent absent absent")), "reproduced")
        self.assertEqual(result(runs("wrong wrong wrong", "wrong wrong wrong")), "older")
        self.assertEqual(result(runs("right right right", "broken broken broken")), "not happening")
        for head, base in (("wrong right wrong", "right right right"), ("wrong wrong wrong", "right wrong right"), ("wrong wrong wrong", "broken broken broken"),
                           ("broken broken broken", "right right right"), ("absent absent absent", "right right right"), ("wrong wrong wrong", "right absent right")):
            self.assertEqual(result(runs(head, base)), "no result")

    def test_a_bug_needs_three_yes(self):
        say = lambda *v: dict(zip(("happens", "reachable", "wrong"), v))
        self.assertEqual(real(say("yes", "yes", "yes")), "yes")
        self.assertEqual(real(say("yes", "unsure", "yes")), "unsure")
        self.assertEqual(real(say("unsure", "yes", "no")), "no")

    def test_judges_are_told_not_to_rate(self):
        self.assertIn("plays no part in any answer", JUDGE.format(evidence=""))


if __name__ == "__main__":
    main()

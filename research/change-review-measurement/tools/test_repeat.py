import json
from unittest import TestCase, main

from repeat_judge import answers, verdict
from repeat_match import clusters, same, state, tally


def f(tier):
    return dict(tier=tier)


class RepeatTests(TestCase):
    def test_grouping_reply(self):
        keys = dict(I1=(0, f("fix")), I2=(1, f("fix")), I3=(1, f("ask")))
        self.assertEqual(same('{"groups":[["I1","I2","I3"]]}', keys), {frozenset(p) for p in (("I1", "I2"), ("I1", "I3"), ("I2", "I3"))})
        self.assertEqual(same('{"groups":[]}', keys), set())
        for bad in ({"groups": [["I1", "I2"], ["I2", "I3"]]}, {"groups": [["I1", "I9"]]}, {}):
            with self.assertRaises(ValueError):
                same(json.dumps(bad), keys)
        self.assertEqual(sorted(map(len, clusters(keys, {frozenset(("I1", "I3"))}))), [1, 2])

    def test_tally(self):
        bugs = [[(0, f("fix")), (1, f("ask"))], [(0, f("fix")), (1, f("withheld"))], [(1, f("fix"))], [(0, f("withheld"))],
                [(0, f("withheld")), (0, f("ask")), (1, f("fix"))]]
        self.assertEqual(state(bugs[4], 0), "shown")
        self.assertEqual(state([(0, f("follow_up"))], 0), "not shown")
        got = tally(bugs)
        self.assertEqual((got["shown"], got["shown_by_both"], got["shown_by_either"]), ([3, 3], 2, 4))
        self.assertEqual((got["other_run_raised_it"], got["other_run_never_raised_it"], got["raised_by_both"]), (1, 1, 3))

    def test_judge_reply_may_have_text_around_it(self):
        row = [dict(key="B1", real="yes")]
        for text in (json.dumps(dict(answers=row)), "I read {both} versions.\n" + json.dumps(dict(answers=row)), "```json\n" + json.dumps(dict(answers=row), indent=1) + "\n```"):
            self.assertEqual(answers(text), row)
        with self.assertRaises(ValueError):
            answers("no object")

    def test_verdict_needs_both_judges(self):
        say = lambda real, cause: dict(real=real, cause=cause)
        self.assertEqual(verdict(say("yes", "change"), say("yes", "asked")), "in scope")
        self.assertEqual(verdict(say("yes", "before"), say("yes", "before")), "out of scope")
        self.assertEqual(verdict(say("no", "change"), say("no", "before")), "not a bug")
        for b in (say("yes", "before"), say("no", "change"), say("yes", "unsure"), say("unsure", "change")):
            self.assertEqual(verdict(say("yes", "change"), b), "unsettled")


if __name__ == "__main__":
    main()

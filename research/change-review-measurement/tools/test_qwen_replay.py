from unittest import TestCase

from qwen_replay import harm_delta, matched, ratings


class ReplayTests(TestCase):
    def test_speed_includes_failed_calls(self):
        def row(ms, ok=True):
            return dict(call=dict(wall_ms=ms), parsed=dict(usable=ok), prompt="one")

        result = matched({"a": row(1000), "b": row(2000)},
                         {"a": row(500), "b": row(3000, False)}, 2)
        self.assertEqual(result["faster_8bit"], 1)
        self.assertEqual(result["splash"], dict(usable=1, total_s=3.5, median_s=1.75))
        with self.assertRaises(ValueError):
            matched({"a": row(500)}, {"a": dict(row(500), prompt="two")}, 1)
        with self.assertRaises(ValueError):
            matched({}, {}, 1)

    def test_partial_report_does_not_gain_top_three_credit(self):
        ref = dict(batches={"r": [[("a", "1")], [("b", "2")]]}, blind={})
        rows = {"r-b0": dict(parsed=dict(usable=True, ratings={"a": "limited"})),
                "r-b1": dict(parsed=dict(usable=False, ratings={"b": "serious"}))}
        answers = ratings(rows, ref["batches"])
        self.assertEqual(answers, {"r/1": "limited"})
        result = harm_delta(answers, {"r/1": "limited", "r/2": "serious"}, ref)
        self.assertEqual(result["complete_reports"], 0)
        self.assertEqual(result["shared"], 1)

    def test_membership_and_rating_changes_are_distinct(self):
        ids = ("1", "2", "3", "4")
        ref = dict(batches={"r": [[(i, i) for i in ids]]},
                   blind={"r/2": dict(claude="limited", codex="limited"),
                          "r/4": dict(claude="limited", codex="serious")})
        old = {"r/" + i: "limited" for i in ids}
        result = harm_delta(old, old | {"r/2": "serious", "r/4": "serious"}, ref)
        self.assertEqual(result, dict(shared=4, changed=2, agreed_changed=1, complete_reports=1,
                                      changed_reports=1, replaced_top_three=1))

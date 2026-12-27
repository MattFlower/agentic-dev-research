import json
from unittest import TestCase, main

from coverage_trial import COVER, LISTED, READ_LIST, decode, parsed


class CoverageTests(TestCase):
    def test_reply_may_have_text_around_the_object(self):
        body = dict(summary="", findings=[dict(title="t", file="a.ts", line=3, failure_scenario="f")],
                    behaviors=[dict(behavior="b", place="p", situation="s", result="holds")])
        for text in (json.dumps(body), "Here it is:\n```json\n" + json.dumps(body, indent=1) + "\n```\n"):
            got = parsed(dict(reply=text))
            self.assertEqual([f["id"] for f in got["findings"]], ["F1"])
            self.assertEqual(got["behaviors"][0]["id"], "E1")
        self.assertEqual(parsed(dict(reply='{"findings": []}'))["behaviors"], [])
        for text in ("no object", '{"other": 1}', '{"findings": "none"}'):
            self.assertIsNone(parsed(dict(reply=text)))

    def test_codex_events(self):
        rows = [dict(type="item.completed", item=dict(type="command_execution", command="rg x")),
                dict(type="item.completed", item=dict(type="agent_message", text="first")),
                dict(type="item.completed", item=dict(type="agent_message", text="last"))]
        end = [dict(type="turn.completed", usage=dict(output_tokens=1))]
        lines = lambda r: "\n".join(map(json.dumps, r))
        self.assertEqual(decode("codex", lines(rows + end)), ("last", ["rg x"], dict(tokens=dict(output_tokens=1))))
        self.assertIsNone(decode("codex", lines(rows))[0])  # a turn that never finished

    def test_claude_errors_are_not_replies(self):
        ok = json.dumps(dict(type="result", result="r", is_error=False, total_cost_usd=1))
        bad = json.dumps(dict(type="result", result="limit reached", is_error=True))
        self.assertEqual(decode("opus", ok)[0], "r")
        self.assertIsNone(decode("opus", bad)[0])
        self.assertIsNone(decode("opus", "")[0])

    def test_prompts_name_no_case(self):
        for text in (COVER, LISTED, READ_LIST):
            for word in ("smoke", "submodule", "origin", "limitless", "filter", "effort"):
                self.assertNotIn(word, text.lower())


if __name__ == "__main__":
    main()

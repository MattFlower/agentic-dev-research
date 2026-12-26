import json
from unittest import TestCase
from unittest.mock import patch

from qwen_codex import MODEL, Paired, normalize, terminal


class HarnessTests(TestCase):
    def test_sampling_is_shared_but_instructions_and_tools_stay(self):
        body = dict(model=MODEL, stream=True, instructions="Review", tools=[{"name": "plan"}],
                    input=[dict(role="user", content=[dict(type="input_text", text="Test")])])
        with self.assertRaises(ValueError):
            normalize(body, "Other")
        with self.assertRaises(ValueError):
            normalize(dict(body, model="other"), "Test")
        out = normalize(body, "Test\n")
        self.assertEqual(out["input"][0]["content"][0]["text"], "Test\n")
        self.assertEqual(out["instructions"], "Review")
        self.assertEqual(out["tools"], [{"name": "plan"}])
        self.assertEqual(out["reasoning"]["effort"], "off")
        self.assertEqual(out["temperature"], 0)
        self.assertFalse(out["store"])

    def test_stream_requires_terminal_event_for_this_model(self):
        def event(model):
            data = dict(type="response.completed", response=dict(model=model))
            return ("data: " + json.dumps(data) + "\n\n").encode()

        self.assertEqual(terminal(event(MODEL)), {"model": MODEL})
        for bad in (event("other"), b"data: [DONE]\n"):
            with self.assertRaises(ValueError):
                terminal(bad)

    def test_prompts_alternate_without_extra_calls_when_scoring(self):
        calls = []

        class Fake:
            def __init__(self, codex):
                self.codex = codex

            def chat_completion(self, prompt):
                calls.append((self.codex, prompt))
                return calls[-1]

        with patch("qwen_codex.Client", Fake):
            pair = Paired()
        for arm in ("direct", "codex"):
            pair.arm = arm
            for p in ("x", "y"):
                self.assertEqual(pair.chat_completion(p), (arm == "codex", p))
        self.assertFalse(pair.pending)
        self.assertEqual(calls, [(False, "x"), (True, "x"), (True, "y"), (False, "y")])

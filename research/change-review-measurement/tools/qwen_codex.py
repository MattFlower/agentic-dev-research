"""Measure the Codex CLI wrapper on the same dev prompts and local Responses endpoint."""
import argparse
from collections import deque
import hashlib
import http.client
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import threading
import time

MODEL = "Qwen4-35B-A3B-8bit"
CLI = "/Applications/oMLX.app/Contents/MacOS/omlx-cli"


def normalize(body, prompt):
    """Keep Codex instructions and tool definitions. Fix the generation controls."""
    if body.get("model") != MODEL or not body.get("stream"):
        raise ValueError("Unexpected model or transport")
    texts = [c["text"] for m in body["input"] if m.get("role") == "user"
             for c in m["content"] if c.get("type") == "input_text"]
    if not texts or texts[-1].strip() != prompt.strip():
        raise ValueError("Stage prompt changed")
    # Preserve even trailing whitespace that the CLI trims from stdin.
    for m in reversed(body["input"]):
        if m.get("role") == "user":
            next(c for c in reversed(m["content"]) if c.get("type") == "input_text")["text"] = prompt
            break
    body.update(store=False, temperature=0, max_output_tokens=16384, reasoning={"effort": "off"})
    return body


def generate(body, key):
    conn = http.client.HTTPConnection("127.0.0.1", 8989, timeout=180)
    try:
        conn.request("POST", "/v1/responses", json.dumps(body),
                     {"Authorization": "Bearer " + key, "Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"oMLX HTTP {response.status}")
        return response.read()
    finally:
        conn.close()


def terminal(data):
    for line in data.splitlines():
        if line.startswith(b"data: ") and line != b"data: [DONE]":
            event = json.loads(line[6:])
            if event["type"] in ("response.completed", "response.incomplete"):
                result = event["response"]
                if result["model"] != MODEL:
                    raise ValueError("Wrong response model")
                return result
    raise ValueError("No terminal response event")


def launch(prompt, status, complete, *, strip_tools=False):
    """Expose only this model and one authenticated request on an ephemeral loopback port."""
    token = secrets.token_urlsafe()
    captured = {}

    class Local(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def send(self, response, mime="application/json"):
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(response)))
            self.end_headers()
            self.wfile.write(response)

        def authorized(self):
            return self.headers.get("Authorization") == "Bearer " + token

        def do_GET(self):
            if self.path == "/health":
                self.send(b'{"status":"ok"}')
            elif self.path == "/v1/models/status" and self.authorized():
                self.send(json.dumps({"models": [status]}).encode())
            else:
                self.send_error(404)

        def do_POST(self):
            if self.path != "/v1/responses" or not self.authorized() or captured:
                self.send_error(403)
                return
            try:
                raw = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                body = normalize(raw, prompt)
                if strip_tools:
                    for field in ("tools", "tool_choice", "parallel_tool_calls"):
                        body.pop(field, None)
                captured.update(instructions=len(body.get("instructions", "")),
                                tools=len(body.get("tools", [])))
                if not captured["instructions"]:
                    raise ValueError("No Codex instructions")
                captured["data"] = complete(body)
                if any(o["type"].endswith("_call") for o in terminal(captured["data"])["output"]):
                    # A one-shot test may count a tool request as a failure but never run it.
                    captured["tool_request"] = True
                    self.send_error(400)
                else:
                    self.send(captured["data"], "text/event-stream")
            except Exception as exc:
                captured["failure"] = exc
                self.send_error(400)

    with tempfile.TemporaryDirectory() as home, HTTPServer(("127.0.0.1", 0), Local) as server:
        folder = Path(home)
        (folder / ".codex").mkdir()
        output = folder / "answer"
        env = dict(HOME=home, CODEX_HOME=str(folder / ".codex"), TMPDIR=home,
                   PATH=os.environ["PATH"], NO_PROXY="127.0.0.1,localhost", LANG="en_US.UTF-8")
        # The short-lived proxy token stays separate from the oMLX credential.
        settings = folder / ".omlx"
        settings.mkdir()
        (settings / "settings.json").write_text(json.dumps({"auth": {"api_key": token}}))
        # Restrict the launcher and its children to loopback. Pin the provider again
        # after 'exec' since some CLI versions drop the launcher's global overrides.
        policy = ('(version 1)(allow default)(deny network-outbound)'
                  '(allow network-outbound (remote ip "localhost:*"))')
        url = f"http://127.0.0.1:{server.server_port}/v1"
        suffix = hashlib.sha256(url.encode()).hexdigest()[:12]
        catalog = folder / ".codex" / f"omlx-codex-models-{suffix}.json"
        args = ["/usr/bin/sandbox-exec", "-p", policy,
                CLI, "launch", "codex", "--model", MODEL, "--host", "127.0.0.1",
                "--port", str(server.server_port), "--", "exec", "--skip-git-repo-check",
                "-m", MODEL, "-c", 'model_provider="omlx"', "-c", 'model_providers.omlx.name="oMLX"',
                "-c", f'model_providers.omlx.base_url="{url}"',
                "-c", f'model_catalog_json="{catalog}"',
                "-c", 'model_providers.omlx.env_key="OMLX_API_KEY"',
                "-c", "model_providers.omlx.request_max_retries=0",
                "-c", "model_providers.omlx.stream_max_retries=0",
                "--ephemeral", "-s", "read-only", "--disable", "shell_tool",
                "--disable", "apps", "--disable", "memories", "-c", 'web_search="disabled"',
                "-c", "analytics.enabled=false", "-o", str(output), "-"]
        worker = threading.Thread(target=server.serve_forever, args=(0.02,), daemon=True)
        worker.start()
        try:
            proc = subprocess.run(args, input=prompt, cwd=folder, env=env, text=True,
                                  capture_output=True, timeout=220)
        finally:
            server.shutdown()
            worker.join()
        if "failure" in captured:
            raise captured["failure"]
        if "data" not in captured:
            raise RuntimeError(f"Launcher did not reach local provider (exit {proc.returncode})")
        captured["exit"] = proc.returncode
        return captured, output.read_text() if output.exists() and not proc.returncode else ""


class Client:
    def __init__(self, codex, *, strip_tools=False):
        import benchmark as bench
        self.codex = codex
        self.strip_tools = strip_tools
        self.key = bench.load_local_api_key()
        self.server = bench.LocalOmlxClient(bench.DEFAULT_ENDPOINT, self.key, MODEL,
                                           required_engine="splash")

    def chat_completion(self, prompt, *, reasoning_effort, temperature, max_tokens):
        if (reasoning_effort, temperature, max_tokens) != ("off", 0, 16384):
            raise ValueError("Wrong settings")
        before = self.server.preflight()
        status = self.server._request_json("/v1/models/status")
        info = next(m for m in status["models"] if m["id"] == MODEL)
        timing = {}

        def complete(body):
            self.server.preflight()
            begin = time.monotonic()
            data = generate(body, self.key)
            timing["server_ms"] = (time.monotonic() - begin) * 1000
            return data

        start = time.monotonic()
        if self.codex:
            meta, content = launch(prompt, info, complete, strip_tools=self.strip_tools)
            result = terminal(meta.pop("data"))
        else:
            user = dict(role="user", content=[dict(type="input_text", text=prompt)])
            body = normalize(dict(model=MODEL, stream=True, input=[user]), prompt)
            result = terminal(complete(body))
            content = "".join(c["text"] for o in result["output"] if o["type"] == "message"
                              for c in o["content"] if c["type"] == "output_text")
            meta = dict(instructions=0, tools=0)
        elapsed = (time.monotonic() - start) * 1000
        usage = result["usage"]
        meta.update(timing)
        if usage.get("output_tokens_details", {}).get("reasoning_tokens"):
            raise RuntimeError("Unexpected reasoning tokens in off run")
        usage.update(prompt_tokens=usage["input_tokens"], completion_tokens=usage["output_tokens"],
                     prompt_tokens_details=usage.get("input_tokens_details", {}),
                     completion_tokens_details=usage.get("output_tokens_details", {}))
        choice = dict(message=dict(content=content), finish_reason=result["status"])
        return dict(error=None, wall_ms=elapsed, mem_before=before, mem_after=self.server.preflight(),
                    response=dict(model=MODEL, choices=[choice], usage=usage), harness=meta)


class Paired:
    """Alternate which arm goes first. Use the existing scorer for each arm."""
    timeout_s = 180

    def __init__(self):
        self.clients = {"direct": Client(False), "codex": Client(True)}
        self.pending = deque()
        self.index = 0

    def chat_completion(self, prompt, **settings):
        if self.arm == "direct":
            order = ("direct", "codex") if self.index % 2 == 0 else ("codex", "direct")
            self.index += 1
            pair = {arm: self.clients[arm].chat_completion(prompt, **settings) for arm in order}
            self.pending.append((prompt, settings, pair["codex"]))
            return pair["direct"]
        original, expected, answer = self.pending.popleft()
        if (original, expected) != (prompt, settings):
            raise ValueError("Scoring replay differs from paired request")
        return answer


def stages(bench):
    return [
        ("harm-off-1", bench.run_harm_stage, {}),
        ("pairing-unmerged-orig-off", bench.run_unmerged_pairing_stage, {"order": "original"}),
        ("pairing-unmerged-perm-off", bench.run_unmerged_pairing_stage, {"order": "permuted"}),
        ("postcheck-off-1", bench.run_postcheck_stage, {"cohort": "stratified"}),
    ]


def run(root, strip_tools=False):
    import benchmark as bench
    if strip_tools:
        client = Client(True, strip_tools=True)
        client.timeout_s = 180
        arms = ["instructions"]
    else:
        client = Paired()
        arms = list(client.clients)
    results = {a: dict(model_id=MODEL, arm=a, runs={}) for a in arms}
    for name, func, options in stages(bench):
        for arm, result in results.items():
            client.arm = arm
            result["runs"][name] = func(client, name, root / arm, "off", 0, 16384, **options)
            (root / (arm + ".json")).write_text(json.dumps(result, indent=2))
        if not strip_tools and client.pending:
            raise ValueError("Incomplete scoring replay")


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "local-models"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("mode", choices=["paired", "probe", "instructions"])
    args = parser.parse_args()
    os.umask(0o077)
    args.root.mkdir(parents=True, exist_ok=True, mode=0o700)
    if args.mode == "probe":
        for codex in (False, True):
            reply = Client(codex).chat_completion('Return only {"number":42} as JSON.',
                reasoning_effort="off", temperature=0, max_tokens=16384)
            print(reply["harness"], reply["response"]["choices"], reply["response"]["usage"])
    else:
        if any(args.root.iterdir()):
            parser.error("Use a new private directory for each paired replay")
        run(args.root, strip_tools=args.mode == "instructions")

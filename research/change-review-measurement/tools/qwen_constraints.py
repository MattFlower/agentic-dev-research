"""Local follow-ups for two different failures, reasoning overruns and invalid JSON shapes."""
import argparse
import json
import os
from pathlib import Path
import sys


def overlaps_format():
    def obj(**fields):
        return dict(type="object", properties=fields, required=list(fields),
                    additionalProperties=False)

    item = obj(general=dict(type="string"), focused=dict(type="string"))
    schema = obj(overlaps=dict(type="array", items=item))
    return dict(type="json_schema", json_schema=dict(name="overlaps", strict=True, schema=schema))


def main(source, output, mode):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "local-models"))
    import benchmark as bench

    control = dict(thinking_budget=4096) if mode == "budget" else dict(response_format=overlaps_format())

    class Constrained(bench.LocalOmlxClient):
        def _request_json(self, path, payload=None, timeout_s=None):
            if path == "/v1/chat/completions":
                payload = dict(payload, **control)
            return super()._request_json(path, payload, timeout_s)

    model = "Qwen4-35B-A3B-8bit"
    client = Constrained(bench.DEFAULT_ENDPOINT, bench.load_local_api_key(), model,
                         required_engine="splash", timeout_s=180)
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    if mode != "budget":
        run = bench.run_postcheck_stage(client, "postcheck-off-schema", output, "off", 0, 16384,
                                         cohort="stratified", schema_reminder=mode == "both")
        run["settings"].update(control)
        (output / "schema.json").write_text(json.dumps(run, indent=2))
        return
    jobs, _, _ = bench.load_harm_inputs()
    saved = {p.stem: json.loads(p.read_text()) for p in source.glob("*.json")}
    if set(saved) != {j["id"] for j in jobs}:
        raise ValueError("Expected the complete original harm run")
    for job in jobs:
        old = saved[job["id"]]
        response = old["call"]["response"]
        if old["prompt"] != job["prompt"] or response["model"] != model:
            raise ValueError("Expected matching dev input and model")
        if response["choices"][0]["finish_reason"] != "length":
            continue
        call = client.chat_completion(job["prompt"], reasoning_effort="low",
                                      temperature=0, max_tokens=16384)
        reply = call["response"]["choices"][0]["message"]
        parsed = bench.parse_harm_response(reply.get("content"), job["keys"])
        bench.save_private_record(output, job["id"], job["prompt"], call, parsed)
        metrics = bench.extract_telemetry(call)
        print(job["id"], metrics["reasoning_tokens"], metrics["visible_tokens"],
              metrics["finish_reason"], parsed["usable"], round(call["wall_ms"] / 1000, 2),
              flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("schema", "budget", "both"))
    parser.add_argument("output", type=Path)
    parser.add_argument("--source", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    if args.mode == "budget" and args.source is None:
        parser.error("--source must point to the private harm-low-1 directory")
    main(args.source, args.output, args.mode)

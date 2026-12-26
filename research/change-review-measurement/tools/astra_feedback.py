"""Secondary comparison on the available GPT-6 Astra. Only run contacts Codex."""
import argparse
from hashlib import sha256
import json
from random import Random
from pathlib import Path
from statistics import median
import subprocess
from tempfile import TemporaryDirectory
import time

from feedback import DOC, fingerprint, private, read, validate
from feedback_grade import grade_task
from feedback_wait import evaluate
from discovery_witness import grade as discovery_grade

MODEL = "gpt-6-astra"
COMMAND = ["codex", "exec", "--disable", "shell_tool", "--disable", "unified_exec",
           "--skip-git-repo-check", "--ephemeral", "--ignore-user-config", "--disable", "multi_agent",
           "--disable", "multi_agent_v2", "-c", 'web_search="disabled"', "-s", "read-only",
           "-m", MODEL, "-c", 'model_reasoning_effort="medium"', "-"]


def subset(args):
    first = validate(args.upgrade, "feedback-plan.json")
    schedule = read(args.wait / "private.json")
    discovery = read(args.witness / "private.json")
    identities = read(DOC / "feedback-wait-plan.json"), read(DOC / "witness-plan.json")["prompts"]
    for plan, identity in zip((schedule, discovery), identities, strict=True):
        if fingerprint(plan) != {k:identity[k] for k in ("count", "sha256")}:
            raise ValueError("Unexpected inputs")
    selected = [row for row in first if int(row[0][-2:]) <= 3]
    if len(selected) != 18:
        raise ValueError("Unexpected subset")
    plan = selected + schedule + discovery
    Random("astra-baseline-v1").shuffle(plan)
    return plan


def one(folder, row, paid):
    key, arm, job = row
    path = folder / (key+"-"+arm+".json")
    prompt = job["prompt"].encode()
    digest = sha256(prompt).hexdigest()
    if paid and not path.exists():
        with TemporaryDirectory(dir=folder) as tmp:
            start = time.monotonic()
            with path.with_suffix(".log").open("xb") as log:
                proc = subprocess.run(COMMAND, cwd=tmp, input=prompt, stdout=subprocess.PIPE,
                                      stderr=log, timeout=300, check=True)
            elapsed = round(time.monotonic()-start, 3)
            header = path.with_suffix(".log").read_text().split("\nuser\n",1)[0]
            data = dict(command=COMMAND, sha256=digest, version=header.splitlines()[0],
                        seconds=elapsed, reply=dict(result=proc.stdout.decode()))
            with path.open("x") as f:
                json.dump(data, f)
    saved = read(path)
    header, sep, transcript = path.with_suffix(".log").read_text().partition("\nuser\n")
    required = {"model: "+MODEL, "sandbox: read-only", "reasoning effort: medium", "provider: openai"}
    if (saved["command"] != COMMAND or saved["sha256"] != digest or not sep
            or not required.issubset(header.splitlines()) or not transcript.startswith(job["prompt"])
            or not saved["reply"]["result"].strip()):
        raise ValueError("Unverified Astra call: " + path.name)
    if paid:
        print(key, arm, saved["seconds"], flush=True)
    return (key, arm), saved


def timings(records):
    seconds = [r["seconds"] for r in records]
    return dict(calls=len(seconds), cli=sorted(set(r["version"] for r in records)),
                total_s=round(sum(seconds),3), median_s=round(median(seconds),3))


def grade(args, plan, calls):
    result = {}
    with TemporaryDirectory(dir=args.out) as d:
        root = Path(d)
        for task in ("export", "restore"):
            result[task] = grade_task(args, task, plan, calls, root / task)
    wait = [row for row in plan if row[0].startswith("wait")]
    records = {(k,a):calls[k,a] for k,a,_ in wait}
    with TemporaryDirectory(dir=args.out) as d:
        result["wait"] = evaluate(args, Path(d), wait, records, usage=timings)
    records = {key:v for key,v in calls.items() if "-" in key[0]}
    result["discovery"] = discovery_grade(records, read(DOC / "witness-plan.json")["observations"], usage=timings)
    result["total"] = timings(list(calls.values()))
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("plan", "run", "grade"))
    for name in ("repo", "binary", "run", "deps", "context", "upgrade", "wait", "witness", "out"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    private(args.run, args.deps, args.context, args.upgrade, args.wait, args.witness, args.out)
    plan = subset(args)
    if args.action == "plan":
        print(json.dumps(fingerprint(plan), indent=2, sort_keys=True))
    else:
        if fingerprint(plan) != read(DOC / "astra-feedback-plan.json"):
            raise ValueError("Changed subset")
        # Resume only explicit HTTP 429s that produced no answer. Keep the
        # original transport diagnostics and never resample an answered call.
        paid = args.action == "run"
        calls = {}
        next_start = 0
        for row in plan:
            path = args.out / (row[0]+"-"+row[1]+".log")
            if paid and path.exists() and not path.with_suffix(".json").exists():
                if "ERROR: exceeded retry limit, last status: 429" not in path.read_text().splitlines()[-1]:
                    raise ValueError("Review previous failed transport")
                path.rename(path.with_suffix(f".{time.time_ns()}.throttled"))
            if paid and not path.with_suffix(".json").exists():
                time.sleep(max(0, next_start - time.monotonic()))
                next_start = time.monotonic() + 13
            key, record = one(args.out, row, paid)
            calls[key] = record
        if args.action == "grade":
            print(json.dumps(grade(args,plan,calls),indent=2,sort_keys=True))

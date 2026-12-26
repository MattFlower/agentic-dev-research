"""Offline diagnostics only. Never replace the original strict results."""
import argparse
from collections import Counter
import json
from pathlib import Path

from discovery_witness import grade
from feedback import DOC, collect_calls, fingerprint, private, read, validate
from feedback_grade import apply
from frontier_results import decode


def final_object(reply):
    lines = reply.strip().splitlines()
    if lines and lines[-1].strip() == "```":
        lines.pop()
    if not lines:
        raise ValueError("Missing final answer")
    text = lines[-1].strip()
    if not isinstance(decode(text), dict):
        raise ValueError("Non-object")
    return text


def check(args):
    plan = read(args.witness / "private.json")
    frozen = read(DOC / "witness-plan.json")
    if fingerprint(plan) != frozen["prompts"]:
        raise ValueError("Discovery prompts changed")
    calls = collect_calls(args.witness, plan, False)
    scored = grade(calls, frozen["observations"])
    if scored != read(DOC / "witness-results.json"):
        raise ValueError("Strict result changed")
    for (key, arm), record in calls.items():
        if scored["results"][key][arm] == "invalid":
            record["reply"]["result"] = final_object(record["reply"]["result"])
    secondary = grade(calls, frozen["observations"])["results"]
    wait = read(args.wait / "private.json")
    if fingerprint(wait)["sha256"] != read(DOC / "feedback-wait-plan.json")["sha256"]:
        raise ValueError("Scheduling prompts changed")
    statuses = Counter()
    records = collect_calls(args.wait, wait, False)
    for key, arm, job in wait:
        _, error = apply(job["prompt"], records[key,arm])
        if error:
            statuses[arm+"-"+error] += 1
    jobs = validate(args.upgrade, "feedback-plan.json")
    calls = collect_calls(args.upgrade, jobs, False)
    rows = read(DOC / "feedback-results.json")["tasks"]
    missed = Counter()
    variants = {}
    for key, arm, job in jobs:
        task = key[:-2]
        result = rows[task]["results"][key][arm]
        code, error = apply(job["prompt"], calls[key,arm])
        if error:
            if error != result["status"]:
                raise ValueError("Retried edit drift")
            continue
        if variants.setdefault((task,code), result["variant"]) != result["variant"]:
            raise ValueError("Inconsistent variant")
        if result.get("complete") and not result["extended"]:
            for label in result["missed"]:
                missed[task+"-"+arm+"-"+label] += 1
    return dict(final_lines=secondary, wait_non_edits=statuses, additional_misses=missed,
                distinct_edits=dict(Counter(t for t,_ in variants)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("upgrade", "wait", "witness"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    private(args.upgrade, args.wait, args.witness)
    print(json.dumps(check(args), indent=2, sort_keys=True))

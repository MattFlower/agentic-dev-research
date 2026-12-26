"""Replay paired dev lists through Claude. Only 'run' and 'swap' make provider calls."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import subprocess
from random import Random
import tempfile
import time

from scenario_replay import captured_accounts
from pairing_trial import BASE
from partner_swap import GROUPS, collisions

MODEL = "claude-opus-5-5"
COMMAND = ["claude", "-p", "--model", MODEL, "--effort", "high",
           "--output-format", "json", "--tools", "", "--strict-mcp-config",
           "--safe-mode", "--no-session-persistence", "--permission-mode", "dontAsk"]
ARMS = ("O1", "P1", "P2", "O2")


def render(left, right):
    def listed(label, rows):
        return "".join(f"- {label}{i}: {r['title'].strip()} ({r['file'].strip()}:{r['line']})\n"
                       + "  " + r["failureScenario"].strip().replace("\n", " ") + "\n"
                       for i, r in enumerate(rows, 1))
    return (BASE + "# Reviewer A\n\n" + listed("A", left) + "\n# Reviewer B\n\n" + listed("B", right)
            + "\nReply with one JSON object and nothing else, naming each pair by its two labels:\n\n"
            + chr(96)*3 + 'json\n{ "pairs": [ { "a": "A1", "b": "B2" } ] }\n' + chr(96)*3 + "\n")


def remap(case, side, rows, shuffled):
    keys = [f"{side}{i+1}" for i in range(len(rows))]
    values = keys.copy()
    if shuffled:
        Random(f"unmerged-perm-v1/{case}/{side}").shuffle(values)
        if keys == values:
            values = values[1:] + values[:1]
    return dict(zip(keys, values, strict=True))


def cohort(dev, context):
    cases = {}
    for group, directory in (("pilot", dev), ("new", dev / "scenarios/new"), ("fresh", context)):
        for num in GROUPS[group]:
            case = "review-" + num
            # Checks dev split, request, reviewer identities and the original one-to-one join.
            _, pairs = captured_accounts(dev, directory, case)
            name = case + ".1.json"
            raw = json.loads((directory / "lists" / name).read_text())
            findings = json.loads((directory / "fresh/reports" / name).read_text())["findings"]
            left, right = raw["rows"]
            if render(left, right) != raw["prompt"]:
                raise ValueError("Different captured prompt")
            recorded = sorted([f"A{i+1}", f"B{j+1}"] for i, j in raw["pairs"])
            cases[case] = {}
            for arm in ["O", "P"]:
                a = remap(case, "A", left, arm == "P")
                b = remap(case, "B", right, arm == "P")
                prompt = render([left[int(k[1:])-1] for k in a.values()],
                                [right[int(k[1:])-1] for k in b.values()])
                cases[case][arm] = dict(case=case, map_a=a, map_b=b, rows_a=left, rows_b=right,
                                        prompt=prompt, recorded_pairs=recorded, pairs=pairs, findings=findings)
    return dict(sorted(cases.items()))


def read_call(path, job, command=COMMAND):
    data = json.loads(path.read_text())
    reply = data["reply"]
    if (data["sha256"] != hashlib.sha256(job["prompt"].encode()).hexdigest()
            or data["command"] != command or reply["is_error"] or reply["num_turns"] != 1
            or list(reply["modelUsage"]) != [command[3]] or not isinstance(reply["result"], str)):
        raise ValueError(f"Check private run {path.name}")
    return data


def targeted(job):
    b = {f"B{i}": row for i, row in enumerate(job["rows_b"], 1)}
    for a, old in job["recorded_pairs"]:
        alternatives = collisions(b, old)
        if not alternatives:
            continue
        other, = alternatives
        mapping = job["map_b"].copy()
        mapping[old], mapping[other] = mapping[other], mapping[old]
        prompt = render(job["rows_a"], [b[key] for key in mapping.values()])
        yield "S" + a + "_", dict(job, prompt=prompt, map_b=mapping)


def call(folder, case, arm, job, command=COMMAND):
    if not folder.is_dir() or folder.stat().st_mode & 0o077:
        raise ValueError("Use an existing private directory")
    version = subprocess.check_output(["claude", "--version"], text=True).strip()
    path = folder / f"{case}-{arm}.json"
    if not path.exists():
        with tempfile.TemporaryDirectory(dir=folder) as cwd:
            start = time.monotonic()
            with path.with_suffix(".log").open("xb") as log:
                proc = subprocess.run(command, cwd=cwd, input=job["prompt"].encode(),
                                      stdout=subprocess.PIPE, stderr=log, timeout=300)
            record = dict(command=command, version=version, seconds=round(time.monotonic()-start, 3),
                          sha256=hashlib.sha256(job["prompt"].encode()).hexdigest(),
                          reply=json.loads(proc.stdout))
            with path.open("x") as out:
                json.dump(record, out)
            proc.check_returncode()
    data = read_call(path, job, command)
    print(case, arm, data["seconds"], flush=True)


def run(folder, jobs, swaps):
    def one(case, arm):
        call(folder, case, arm, jobs[case][arm[:-1]])

    def block(item):
        i, case = item
        if swaps:
            for key in jobs[case]:
                if key.startswith("S"):
                    for repeat in ("1", "2"):
                        one(case, key + repeat)
            return
        for arm in (ARMS if i % 2 == 0 else ("P1", "O1", "O2", "P2")):
            one(case, arm)

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(block, enumerate(jobs)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["run", "swap"])
    for name in ["dev", "context", "folder"]:
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    jobs = cohort(args.dev, args.context)
    if args.action == "swap":
        for entries in jobs.values():
            entries.update(targeted(entries["O"]))
        if sum(len(v)-2 for v in jobs.values()) != 11:
            raise ValueError("Unexpected number of interventions")
    run(args.folder, jobs, args.action == "swap")


if __name__ == "__main__":
    main()

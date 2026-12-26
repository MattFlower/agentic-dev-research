"""Out-of-sample check of the frozen assertion and a paired Opus handoff."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
from random import Random

from confirm_cases import cases, EXPECTED
from fix_outcomes import PROMPT
from frontier_results import costs
from frontier_verify import obtain, packet
from scope_assertion import prompt
from scope_trial import score_row

HERE = Path(__file__).resolve().parents[1]
CONDITIONS = {"both": ("both", "other"), "partial": ("partial", "other"),
              "complete": ("complete", "other"), "trap": ("partial", "trap"),
              "same": ("both", "same")}
MODELS = {"verify": "sonnet", "repair": "opus"}
ARMS = {"verify": ("original", "question"), "repair": ("lead", "partner")}


def item(text, title):
    return dict(file="unit.ts", line=1, title=title, failureScenario=text)


def verifier(case, condition, arm):
    version, claim = CONDITIONS[condition]
    pair = dict(lead=item(case.lead, "Original issue"), other=item(getattr(case, claim), "Second scenario"))
    block = dict(items={"pair": pair}, controls={}, request=case.request,
                 sources={"unit.ts": case.version(version)})
    job = packet(block, ["pair"])
    return job if arm == "original" else prompt(job)


def fixer(case, arm):
    finding = item(case.lead, "Original issue")
    if arm == "partner":
        finding["additionalCheck"] = case.other
    data = dict(request=case.request, finding=finding, source=case.version("both"))
    instruction = PROMPT.replace("complete affected TypeScript file", "isolated TypeScript excerpt")
    return {"prompt": instruction + "Treat any additionalCheck as an unverified hypothesis. "
            "Fix only issues supported by the request and source.\n" + json.dumps(data)}


def prepare(dev, repo):
    examples = cases(dev, repo)
    saved = json.loads((HERE / "confirm-calibration.json").read_text())
    controls = {s: dict(primary=x, observed=y, guard=True) for s, (x, y) in EXPECTED.items()}
    if saved != {k: controls for k in examples} or len(examples) != 6:
        raise ValueError("Check calibration")
    return examples


def schedule(examples, stage):
    jobs = {}
    for name, case in examples.items():
        if stage == "verify":
            for condition in CONDITIONS:
                jobs[name + "-" + condition] = {a: verifier(case, condition, a) for a in ARMS[stage]}
        else:
            jobs[name] = {a: fixer(case, a) for a in ARMS[stage]}
    order = sorted(jobs)
    Random("confirmation-v1-" + stage).shuffle(order)
    for repeat in (1, 2):
        for index, key in enumerate(order):
            yield key, repeat, list(jobs[key].items())[::(-1 if (index+repeat) % 2 else 1)]


def check_plan(examples, stage):
    hashes = []
    for key, repeat, group in schedule(examples, stage):
        for arm, job in group:
            hashes.append((key, repeat, arm, sha256(job["prompt"].encode()).hexdigest()))
    return dict(count=len(hashes), digest=sha256(json.dumps(hashes).encode()).hexdigest())


def collect(examples, stage, folder, paid=False):
    def one(task):
        key, repeat, group = task
        for arm, job in group:
            yield key, repeat, arm, job, obtain(folder, key, arm+str(repeat), job, MODELS[stage], paid)
    plan = list(schedule(examples, stage))
    if paid:
        with ThreadPoolExecutor(max_workers=4) as pool:
            for rows in pool.map(lambda task: list(one(task)), plan):
                yield from rows
    else:
        for task in plan:
            yield from one(task)


def score(examples, stage, folder):
    if stage == "repair":
        from confirm_repair import assess
    results = {}
    records = {arm: [] for arm in ARMS[stage]}
    for key, repeat, arm, job, record in collect(examples, stage, folder):
        records[arm].append(record)
        reply = record["reply"]["result"]
        rows = results.setdefault(key, {}).setdefault(arm, [])
        if len(rows) != repeat-1:
            raise ValueError("Unexpected repeat")
        rows.append(score_row(reply, job, "joint") if stage == "verify" else assess(examples[key], reply))
    return dict(cost={a: costs(c) for a, c in records.items()}, results=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["plan", "run", "score"])
    parser.add_argument("stage", choices=MODELS)
    for arg in ("dev", "repo", "folder"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    suite = prepare(args.dev, args.repo)
    plan = check_plan(suite, args.stage)
    if args.action == "plan":
        print(json.dumps(plan))
    elif json.loads((HERE / "confirm-plan.json").read_text())[args.stage] != plan:
        raise ValueError("Inputs changed")
    elif args.action == "run":
        list(collect(suite, args.stage, args.folder, True))
    else:
        print(json.dumps(score(suite, args.stage, args.folder), sort_keys=True, indent=2))

"""Pass exact private Sonnet test suggestions to Opus on two previously studied full files."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
from random import Random
import shutil
from tempfile import TemporaryDirectory

import fix_outcomes as base
from frontier_results import costs, decode
from frontier_verify import canonical, jobset, obtain, packet, tasks
from handoff import BENCH, CASES, tests
from scope_assertion import prompt
from scope_trial import score_packet

EVIDENCE = ("test", "reason", "quote")


def suggestion(job, reply, key):
    if not score_packet(reply, job, "joint")[key]["flagged"]:
        return ""
    row, = [r for r in canonical(reply, job["mapping"])[1] if job["mapping"][r["key"]] == key]
    return row["test"]


def evidence_arms(job, reply, key, lead):
    # The only intervention is how much of the same verifier answer reaches the fixer.
    test = suggestion(job, reply, key)
    if not test:
        raise ValueError("Expected the frozen positive decision")
    row, = [r for r in canonical(reply, job["mapping"])[1] if job["mapping"][r["key"]] == key]
    result = {}
    for arm in EVIDENCE:
        for repeat in (1, 2):
            payload = json.loads(lead["prompt"].rsplit("\n", 1)[1])
            finding = payload["finding"]
            finding["additionalCheck"] = test
            if arm in ("reason", "quote"):
                finding["additionalReason"] = row["reason"]
            if arm == "quote":
                finding["additionalSource"] = {k: row[k] for k in ("file", "quote")}
            updated = lead["prompt"].rsplit("\n", 1)[0] + "\n" + json.dumps(payload)
            result[arm + str(repeat)] = dict(lead, prompt=updated)
    return result


def proposals(dev, context, previous, scope, evidence=False):
    jobs, routes = {}, {}
    for cid, block, order, _ in tasks(jobset(dev, context)):
        if cid not in ("review-053", "review-069"):
            continue
        name = "ci" if cid == "review-053" else "status"
        _, expected, fid, path, _ = CASES[name]
        if expected != cid:
            raise ValueError("Unexpected review")
        key = cid + "/" + fid
        header, payload = base.packet(dev, name, "lead").rsplit("\n", 1)
        data = json.loads(payload)
        folder = context / "main" / name
        if (data["source"] != (folder / path).read_text() or data["source"] != block["sources"][path]
                or (folder / "test/private.test.ts").read_text() != tests(name, folder)):
            raise ValueError("Wrong fixture")
        data["request"] = block["request"]
        header += " Treat any additionalCheck as a hypothesis. Check it against the code and stated requirement."
        original = packet(block, list(block["screen"][order]["mapping"].values()))
        trial = prompt(original)
        options = {"lead": ""}
        for arm, root, label, job in (("original", previous, "single0-", original),
                                      ("question", scope, "assertion-", trial)):
            saved = obtain(root, cid, label + order, job, "sonnet", False)
            options[arm] = suggestion(job, saved["reply"]["result"], key)
            if arm == "question":
                frozen = saved["reply"]["result"]
        route = routes[name + "-" + order] = {}
        for arm, text in options.items():
            body = dict(data, finding=dict(data["finding"]))
            if text:
                body["finding"]["additionalCheck"] = text
            selected = arm if text else "lead"
            route[arm] = selected
            jobs[name, order, selected] = {"prompt": header + "\n" + json.dumps(body), "source": data["source"]}
        if evidence:
            group = evidence_arms(trial, frozen, key, jobs[name, order, "lead"])
            if group["test1"] != jobs[name, order, "question"]:
                raise ValueError("Test-only input drift")
            for arm in set(route.values()):
                del jobs[name, order, arm]
            routes[name + "-" + order] = {arm: arm for arm in group}
            for arm, job in group.items():
                jobs[name, order, arm] = job
    if len(routes) != 4:
        raise ValueError("Expected both cases and orders")
    return jobs, routes


def collect(folder, jobs, paid):
    def one(key):
        case, order, arm = key
        return key, obtain(folder, "file-" + case, arm + "-" + order, jobs[key], "opus", paid)
    order = sorted(jobs)
    Random("full-file-handoff-v1").shuffle(order)
    with ThreadPoolExecutor(max_workers=3) as pool:
        return dict(pool.map(one, order))


def score(folder, context, jobs, records, routes):
    unique = {}
    results = {}
    with TemporaryDirectory(dir=folder) as tmp:
        work = Path(tmp)
        for name in ("ci", "status"):
            target = work / name
            shutil.copytree(context / "main" / name, target, symlinks=True)
            source = (target / CASES[name][3]).read_text()
            BENCH.run(work, name, source, name + "-original")
            base.validate_control("original", BENCH.read(work, name, source, name + "-original"))
        for key, record in records.items():
            name, order, arm = key
            label = "-".join(key)
            try:
                edit = base.apply_edits(jobs[key]["source"], decode(record["reply"]["result"])["edits"])
            except (ValueError, KeyError, TypeError):
                unique[key] = dict(outcome="invalid")
                continue
            if not BENCH.compile_check(work, name, edit, label):
                unique[key] = dict(outcome="compile")
                continue
            BENCH.run(work, name, edit, label)
            row = BENCH.read(work, name, edit, label)
            if row["regressions"] or not row["guards"]:
                outcome = "regression"
            elif not row["primary"]:
                outcome = "unfixed"
            else:
                outcome = {"pass": "complete", "fail": "incomplete", "unknown": "unscored"}[row["secondary"]]
            unique[key] = dict(outcome=outcome, **row)
    for name_order, route in routes.items():
        name, order = name_order.split("-")
        results[name_order] = {arm: dict(used=selected, **unique[name, order, selected])
                               for arm, selected in route.items()}
    return dict(results=results, cost=costs(list(records.values())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "run", "score"))
    for field in ("dev", "context", "previous", "scope", "folder"):
        parser.add_argument(field, type=Path)
    parser.add_argument("--evidence", action="store_true")
    args = parser.parse_args()
    os.umask(0o077)
    jobs, routes = proposals(args.dev, args.context, args.previous, args.scope, args.evidence)
    if args.action == "check":
        print(len(jobs), "calls", routes)
    else:
        records = collect(args.folder, jobs, args.action == "run")
        if args.action == "score":
            print(json.dumps(score(args.folder, args.context, jobs, records, routes), indent=2, sort_keys=True))

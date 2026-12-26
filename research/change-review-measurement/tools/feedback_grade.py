"""Score paired proposals using compiled code, with no model judge."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from feedback import ARMS
from frontier_results import costs, decode
from reason_poller import edit
from repair_context import saved_cases
from repair_stress import RepairBench
from upgrade_checks import CHECKS, controls, probe, run_tests
from upgrade_recheck import EXTRA
from upgrade_trial import TASKS, snapshot


def apply(prompt, record):
    source = json.loads(prompt[prompt.index('{"request": '):])["source"]
    code = edit(source, record)
    if code is not None:
        return code, None
    try:
        empty = decode(record["reply"]["result"])["edits"] == []
    except (TypeError, ValueError, KeyError):
        empty = False
    return None, "abstain" if empty else "invalid"


def summarize(rows, arms=ARMS):
    if not rows or any(v.keys() != set(arms) for v in rows.values()):
        raise ValueError("Incomplete paired cohort")
    summary = {}
    for arm in arms:
        cells = [block[arm] for block in rows.values()]
        graded = [r for r in cells if r["status"] == "tested"]
        summary[arm] = dict(attempts=len(cells), status=dict(Counter(r["status"] for r in cells)),
                            variants=len({r["variant"] for r in cells if "variant" in r}),
                            **{k: sum(r[k] for r in graded) for k in
                               ("primary", "existing", "guards", "complete", "extended")})
    pairs = {}
    for a, b in combinations(arms, 2):
        outcomes = Counter((bool(v[a].get("complete")), bool(v[b].get("complete"))) for v in rows.values())
        pairs[a + "_" + b] = dict(first=outcomes[True, False], second=outcomes[False, True],
                                   both=outcomes[True, True], neither=outcomes[False, False])
    return dict(arms=summary, paired=pairs, results=rows)


def grade_task(args, task, plan, calls, root):
    n, target, _, _ = TASKS[task]
    case, = [c for c in saved_cases(args.run) if c["id"] == "review-" + n]
    snapshot(args.repo, case, root, args.deps, install=True)
    suite, count, primary, guards = CHECKS[task]
    source = (root / target).read_text()
    bench = RepairBench({task: (None, None, None, target, None)}, {}, {}, None)
    if not bench.compile_check(root.parent, task, source, task + "-base"):
        raise ValueError("Compiler baseline")
    inventory = None
    extra = EXTRA[task]
    for label, code in controls(task, source).items():
        inventory, failed, _ = probe(root, task, code, inventory, extra=extra)
        ordinary = [k for k in failed if not k.startswith("hidden ")]
        missed = {k[7:] for k in failed if k.startswith("hidden ")}
        expected = {"original": primary | ({"middle", "mixed"} if task == "restore" else set()),
                    "positive": set(), "permissive": guards | extra if task == "export" else {"writes"}}
        if missed != expected[label] or bool(ordinary) != (label == "permissive"):
            raise ValueError("Control drift")
    (root / target).write_text(source)
    files = ["./test/" + suite + ".test.ts"]
    existing, bad, _ = run_tests(root, task, files, count=count)
    if bad:
        raise ValueError("Broken baseline")
    cache, rows = {}, {}
    for key, arm, job in plan:
        if not key.startswith(task):
            continue
        row = rows.setdefault(key, {})
        if arm in row:
            raise ValueError("Repeated arm")
        code, error = apply(job["prompt"], calls[key, arm])
        if error:
            row[arm] = dict(status=error)
            continue
        if code not in cache:
            result = dict(status="compile", variant=len(cache)+1)
            if bench.compile_check(root.parent, task, code, key + arm):
                _, failed, _ = probe(root, task, code, inventory, extra=extra)
                ordinary = [k for k in failed if not k.startswith("hidden ")]
                missed = {k[7:] for k in failed if k.startswith("hidden ")}
                _, actual, _ = run_tests(root, task, files, existing)
                if Counter(actual) != Counter(ordinary):
                    raise ValueError("Standalone and joint results disagree")
                result.update(status="tested", missed=sorted(missed), existing=not ordinary,
                              primary=not (primary & missed), guards=not (guards & missed),
                              complete=not ordinary and not missed - extra, extended=not failed)
            cache[code] = result
        row[arm] = cache[code]
    return summarize(rows)


def grade(args, plan, calls):
    with TemporaryDirectory(dir=args.out) as work:
        def run(task):
            return task, grade_task(args, task, plan, calls, Path(work) / task)
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = dict(pool.map(run, TASKS))
    usage = {arm: costs([c for (_, a), c in calls.items() if a == arm]) for arm in ARMS}
    return dict(tasks=results, usage=usage, total=costs(list(calls.values())))

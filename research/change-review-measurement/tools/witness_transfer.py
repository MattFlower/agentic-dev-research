"""Matched comparison of request vs request plus explicit requirements. Run alone is paid."""
import argparse
from itertools import product
import json
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from discovery_witness import DOMAINS, REVIEW, cases, judge, observe
from feedback import DOC, collect_calls, fingerprint, private, read
from frontier_results import costs
from handoff import CASES, controls
from upgrade_trial import snapshot

# Every condition gets the same observation interface and allowed inputs.
# Only the second gets a concise statement of the desired policy.
INTERFACE = {
    "digest": "One land.blocked event, then [event kind, same PR URL] on another run. "
              "For pr.* use data.url, otherwise data.prUrl. Does the blocked land remain in the digest?",
    "status": "[[run status, PR state], has blocked land record]. Does explainStatus return Landing blocked?",
    "marker": "[text] is a single field. The sole private literal is sample-customer.invalid. "
              "Does the output filter preserve the field verbatim?",
    "quota": "[[billing, zero monthly budget], observed a 0.99 window]. Is this unlimited provider available? "
             "Assume healthy and configured, reserve above 1%, no rate limit, no hard rejection. "
             "If the budget flag is false, there is no budget limit.",
    "excerpt": "[a,b,mode]. For capture pass two diagnostic lines of lengths a and b followed by "
               "'(fail) job alpha' on a new line to extractFailures. Does the failure line survive? "
               "For presentation use formatGateOutput with limit 3000, output of length 6200 ending in "
               "'final cleanup error', and failures containing a+b characters then a newline and "
               "'(fail) job alpha'. Does the result end with 'final cleanup error'?"
}
POLICY = {
    "digest": "Closure, merger or a new landing attempt ends the block for that PR. Approval alone does not.",
    "status": "Only a live open PR can need landing. A succeeded implementation still awaits landing. "
              "Cancelled or resolved runs have no outstanding landing.",
    "marker": "Withhold private literals. A redaction marker can also be ordinary prose.",
    "quota": "Unlimited windows are informational. A zero monthly budget still blocks a metered provider.",
    "excerpt": "Retain one short failing test name during capture. Preserve the end of the command output "
               "when presenting the failure alongside that output."
}


def domain(name):
    cols, _, expr, spec = DOMAINS[name]
    if name == "quota":
        # The budget is defined for metered billing. Bundle constrained fields as one choice.
        cols = [[["free", False], ["metered", False], ["metered", True], ["subscription", False]],
                [False, True]]
        expr = '''(() => {const t=quotaTracker(unlimited(x[0][0]), x[0][1]?{claude:0}:{});
          if(x[1])t.observeWindows("claude",{five_hour:windowSample});return t.isAvailable("claude")})()'''
        def spec(pair, observed):
            return not pair[1]
    if name == "excerpt":
        cols = cols + [["capture", "presentation"]]
        expr = ('x[2]==="capture" ? (' + expr + ') : formatGateOutput({output:"a".repeat(6181)+'
                '"final cleanup error", failures:"x".repeat(x[0]+x[1])+"\\n(fail) job alpha"},3000)'
                '.endsWith("final cleanup error")')
        def spec(a, b, mode):
            return True
    inputs = [list(x) for x in product(*cols)]
    return cols, inputs, expr, [spec(*x) for x in inputs]


def make(args):
    ids = cases(args.dev)
    plan, truth = [], {}
    for name, description in INTERFACE.items():
        cols, inputs, expr, expected = domain(name)
        _, cid, _, path, _ = CASES[name]
        deps = args.early if name == "quota" else args.late
        with TemporaryDirectory(dir=args.out) as tmp:
            root = Path(tmp) / name
            snapshot(args.repo, ids[cid], root, deps, install=True)
            target = root / path
            variants = controls(name, target.read_text())
            truth[name] = {"expected": expected}
            for version in ("original", "full", "trap"):
                code = variants[version]
                values = observe(root, name, target, code, inputs=inputs, expr=expr)
                if (values == expected) != (version == "full"):
                    raise ValueError("Calibration mismatch on " + name + " " + version)
                truth[name][version] = values
                for arm in ("request", "policy"):
                    data = dict(request=ids[cid]["input"]["prompt"], observable=description,
                                columns=cols, path=path, implementation=code)
                    if arm == "policy":
                        data["requirement"] = POLICY[name]
                    prompt = REVIEW.replace("supplied contract", "requested behavior") + json.dumps(data)
                    plan.append((name+"-"+version, arm, dict(prompt=prompt)))
    Random("request-witness-v1").shuffle(plan)
    return plan, truth


def grade(calls, truth):
    results = {}
    for (key, arm), record in calls.items():
        name, version = key.split("-")
        inputs = domain(name)[1]
        results.setdefault(key, {})[arm] = judge(record["reply"]["result"], inputs,
                                                 truth[name][version], truth[name]["expected"])
    return dict(results=results, usage=costs(list(calls.values())))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("plan", "run", "grade"))
    for name in ("repo", "dev", "early", "late", "out"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    private(args.dev.parent, args.early, args.late, args.out)
    if args.action == "plan":
        plan, truth = make(args)
        with (args.out / "private.json").open("x") as f:
            json.dump(plan, f)
        result = dict(prompts=fingerprint(plan), observations=truth)
    else:
        frozen = read(DOC / "witness-transfer-plan.json")
        plan = read(args.out / "private.json")
        if fingerprint(plan) != frozen["prompts"]:
            raise ValueError("Changed prompts")
        if args.action == "run":
            collect_calls(args.out, plan, True, jobs=2)
            raise SystemExit
        fresh, truth = make(args)
        if fingerprint(fresh) != frozen["prompts"] or truth != frozen["observations"]:
            raise ValueError("Changed experiment")
        result = grade(collect_calls(args.out, plan, False), truth)
    print(json.dumps(result, indent=2, sort_keys=True))

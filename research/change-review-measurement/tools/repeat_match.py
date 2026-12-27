"""Do two runs of the same review show the same bugs? Only `run` contacts a provider.

usage: repeat_match.py plan|run|report STUDY EVAL
"""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
from random import Random
import sys

from coverage_trial import call
from unaided_trial import DATA, READERS, answer, read

GROUP = """Several code reviews of the same change produced the findings below, in no particular order.

Group the findings that describe the same bug: the same wrong behavior from the same cause, so that one fix for
either would fix the other. Findings about the same area, the same file or the same kind of mistake are not the
same bug if each needs its own fix. A finding that covers two bugs belongs with the one it mainly describes.

Return one JSON object and nothing else: {"groups":[["I1","I7"],["I2","I5","I9"]]}. List only groups of two or
more. Each id appears at most once. Leave out a finding that matches no other.
""" + DATA
JUDGED = ("opus-xhigh+codex-6.2", "opus-xhigh+codex-6.2-run2")
SHOWN = ("fix", "ask")


def pairs(study, folder):
    """Every change reviewed twice: its set, its name and the two runs' findings."""
    out = []
    for r in read(study / "cohort.json"):
        paths = [study / "reviews" / n / (r["id"] + ".json") for n in "12"]
        if all(p.exists() for p in paths):
            out.append(("shipped", r["name"], [read(p)["findings"] for p in paths]))
    for path in sorted((folder / "models" / JUDGED[0] / "reports").glob("*.json")):
        out.append(("judged", path.name.split(".")[0], [read(folder / "models" / a / "reports" / path.name)["findings"] for a in JUDGED]))
    return out


def job(kind, name, runs):
    items = [(n, f) for n, fs in enumerate(runs) for f in fs]
    Random(f"repeat-{kind}-{name}").shuffle(items)
    keys = {f"I{i}": (n, f) for i, (n, f) in enumerate(items, 1)}
    body = [dict(id=k, file=f["file"], line=f["line"], title=f["title"], failure=f["failureScenario"]) for k, (_, f) in keys.items()]
    return keys, GROUP + json.dumps(dict(findings=body))


def same(reply, keys):
    """The pairs a model put together."""
    groups = (answer(reply) or {}).get("groups")
    flat = [i for g in groups or [] for i in g]
    if groups is None or len(flat) != len(set(flat)) or not set(flat) <= set(keys):
        raise ValueError("Unusable grouping")
    return {frozenset(p) for g in groups for p in combinations(g, 2)}


def clusters(keys, links):
    parent = {k: k for k in keys}
    def top(k):
        while parent[k] != k:
            k = parent[k]
        return k
    for a, b in map(tuple, links):
        parent[top(a)] = top(b)
    out = defaultdict(list)
    for k in keys:
        out[top(k)].append(keys[k])
    return list(out.values())


def truth(labels, case, finding):
    for j in labels.get(case, []):
        if finding["title"] in j.get("titles", []):
            if j["verdict"] != "real":
                return "not a bug" if j["verdict"] == "not_real" else "debatable"
            return "introduced" if j.get("introduced", True) else "out of scope"
    return "unjudged"


def state(bug, run):
    tiers = [f["tier"] for n, f in bug if n == run]
    return "shown" if set(tiers) & set(SHOWN) else "not shown" if tiers else "never raised"


def tally(bugs):
    seen = Counter((state(b, 0), state(b, 1)) for b in bugs)
    both = seen["shown", "shown"]
    once = {s: seen["shown", s] + seen[s, "shown"] for s in ("not shown", "never raised")}
    n1, n2 = (sum(state(b, r) == "shown" for b in bugs) for r in (0, 1))
    raised = [sum(state(b, r) != "never raised" for b in bugs) for r in (0, 1)]
    raised_both = sum("never raised" not in (state(b, 0), state(b, 1)) for b in bugs)
    either = both + sum(once.values())
    return dict(shown=[n1, n2], shown_by_both=both, shown_by_either=either, repeat=round(both / either, 3) if either else None,
                other_run_raised_it=once["not shown"], other_run_never_raised_it=once["never raised"], raised=raised,
                raised_by_both=raised_both, raised_by_either=len(bugs), at_least=round(n1 * n2 / both) if both else None)


def report(study, folder, out):
    labels, result = read(folder / "labels.json")["cases"], {}
    for rule in ("both", "either", *READERS):
        bugs = defaultdict(list)
        for kind, name, runs in pairs(study, folder):
            keys, text = job(kind, name, runs)
            said = [same(call(out / f"{kind}-{name}-{m}.json", m, text)["reply"], keys) for m in READERS]
            links = dict(both=said[0] & said[1], either=said[0] | said[1], **dict(zip(READERS, said)))[rule]
            for bug in clusters(keys, links):
                bugs[kind].append(bug)
                if kind == "judged":
                    facts = {truth(labels, name, f) for _, f in bug}
                    if "introduced" in facts and not facts & {"out of scope", "not a bug"}:
                        bugs["judged, introduced"].append(bug)
        result[rule] = {k: tally(v) for k, v in bugs.items()}
    scope = defaultdict(Counter)
    for kind, name, runs in pairs(study, folder):
        if kind == "judged":
            for f in (f for fs in runs for f in fs):
                scope[f["tier"]][truth(labels, name, f)] += 1
    return dict(matching=result, scope={k: dict(v) for k, v in scope.items()})


if __name__ == "__main__":
    os.umask(0o077)
    study, folder = (Path(p).resolve() for p in sys.argv[2:4])
    target = study / "repeat"
    target.mkdir(exist_ok=True)
    work = [(kind, name, *job(kind, name, runs)) for kind, name, runs in pairs(study, folder)]
    if sys.argv[1] == "plan":
        rows = [(k, n, sha256(t.encode()).hexdigest()) for k, n, _, t in work]
        print(json.dumps(dict(changes=len(rows), findings=sum(len(w[2]) for w in work), most=max(len(w[2]) for w in work),
                              sha256=sha256(json.dumps(rows).encode()).hexdigest())))
    elif sys.argv[1] == "run":
        todo = [(target / f"{k}-{n}-{m}.json", m, t) for k, n, _, t in work for m in READERS]
        with ThreadPoolExecutor(max_workers=8) as pool:
            print(json.dumps(dict(done=sum(r is not None for r in pool.map(lambda j: call(*j), todo)), of=len(todo))))
    else:
        print(json.dumps(report(study, folder, target), indent=1, sort_keys=True))

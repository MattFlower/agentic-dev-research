"""Score the settling study. No provider calls.

usage: settle_report.py known|flip|all STUDY EVAL [WRITER]
`flip` runs each test written for a known bug on the version in which that bug is fixed.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from repeat_judge import answers, ask, bugs, verdict, work as old_work
from settle_judge import judged, result, work as evidence_work
from settle_trial import REPEATS, WRITERS, execute, known, sessions, tree
from unaided_trial import read


def stage(study, folder, name, writer):
    """The recorded result of every claim of a stage, with a claim that has no test as no result."""
    out = {}
    for job in sessions(study, folder, name):
        path = study / "settle" / f"{name}-{writer}" / (job["label"] + ".json")
        if not path.exists():
            continue
        runs = read(path.with_suffix(".runs")) if path.with_suffix(".runs").exists() else {}
        for key, i in job["claims"].items():
            out[job["label"].rsplit("-", 1)[0], i] = result(runs[key]) if key in runs else "no result"
    return out


def stage_one(study, folder, writer):
    got, bad, good = stage(study, folder, "known", writer), {}, {}
    for defect, name, i, *_ in known(study, folder):
        bad[f"{defect} {name}"] = got.get((name + "-defective", i), "missing")
        if (name + "-corrected", i) in got:
            good[f"{defect} {name}"] = got[name + "-corrected", i]
    found = sum(v in ("reproduced", "older") for v in bad.values())
    false = sum(v in ("reproduced", "older") for v in good.values())
    return dict(known_bugs=bad, fixed_code=good, found=found, of=len(bad), false=false, of_fixed=len(good),
                correct=found + sum(v == "not happening" for v in good.values()), qualifies=found >= 10 and false <= 1)


def flip(study, folder, writer):
    """Outcomes on the fixed version of the tests that a known bug fails."""
    cohort, jobs = {r["name"]: r for r in read(study / "cohort.json")}, []
    tests = {(j["name"], i): read(p)["files"].get(k) for j in sessions(study, folder, "known") if j["label"].split("-")[1] == "defective"
             for p in [study / "settle" / f"known-{writer}" / (j["label"] + ".json")] if p.exists() for k, i in j["claims"].items()}
    with TemporaryDirectory(dir=study / "settle/scratch.noindex", ignore_cleanup_errors=True) as own, ThreadPoolExecutor(max_workers=6) as pool:
        for n, (defect, name, i, corrected, fix) in enumerate(known(study, folder)):
            if tests.get((name, i)):
                case = tree(study, cohort[corrected]["head"], Path(own).resolve() / str(n), fix)
                jobs.append((f"{defect} {name}", [pool.submit(execute, case, tests[name, i], "B1") for _ in range(REPEATS)]))
        return {k: [r.result()[0] for r in v] for k, v in jobs}


def before(study, folder):
    """The two judges' answers in the repeatability study."""
    out = {}
    for name, part, agent, text, keys, case in old_work(study, folder):
        for g in answers(ask(study / "repeat/judge" / f"{name}-{part}-{agent}.json", agent, text, study, case)["reply"]):
            out.setdefault((name, keys[g["key"]]), {})[agent] = g
    return out


def ready(study, folder, writer):
    """Whether every reply with evidence is saved. Reading one that is missing would ask the provider for it."""
    target = study / "settle" / f"judge-evidence-{writer}"
    return all((target / f"{n}-{p}-{a}.json").exists() for n, p, a, *_ in evidence_work(study, folder, "evidence", writer))


def verdicts(said):
    return {k: verdict(p["opus"], p["codex"]) for k, p in said.items()}


def stage_two(study, folder, writer):
    got = stage(study, folder, "all", writer)
    was, words = verdicts(before(study, folder)), verdicts(judged(study, folder, "words"))
    shown = {(n, i): "shown" in r["runs"] for n, v in bugs(study, folder).items() for i, r in enumerate(v)}
    out = dict(results=Counter(got.values()), before=Counter(was.values()), words=Counter(words.values()),
               hidden_words=Counter(words[k] for k in words if not shown[k]), results_by_earlier_verdict={})
    for k, v in got.items():
        out["results_by_earlier_verdict"].setdefault(was[k], Counter())[v] += 1
    for w in WRITERS:
        again = stage(study, folder, "again", w)
        if again:
            both = [k for k in again if "no result" not in (got[k], again[k])]
            out[f"again_{w}"] = dict(claims=len(again), same=sum(got[k] == v for k, v in again.items()), with_two_results=len(both),
                                     same_of_those=sum(got[k] == again[k] for k in both),
                                     same_on_the_rule=sum((got[k] == "reproduced") == (again[k] == "reproduced") for k in again),
                                     pairs=Counter(f"{got[k]} / {v}" for k, v in again.items()))
    if ready(study, folder, writer):
        said = judged(study, folder, "evidence", writer)
        evidence = verdicts(said)
        same = lambda a: Counter(a[k] for k in evidence)
        rule = [k for k in evidence if got[k] == "reproduced"]
        hidden = [k for k in rule if not shown[k]]
        sure = [k for k, v in was.items() if v == "in scope" and not shown[k]]
        by_words = [k for k, v in words.items() if v == "in scope" and not shown[k]]
        states = {(n, i): r["runs"] for n, v in bugs(study, folder).items() for i, r in enumerate(v)}
        out |= dict(both_say_it_happens=sum(p["opus"]["happens"] == p["codex"]["happens"] == "yes" for p in said.values()),
                    both_say_reachable=sum(p["opus"]["reachable"] == p["codex"]["reachable"] == "yes" for p in said.values()),
                    unsettled_over=Counter(next((q for q in ("wrong", "cause") if p["opus"][q] != p["codex"][q]), "other")
                                           for k, p in said.items() if evidence[k] == "unsettled"),
                    words_rule_hidden=dict(shown=len(by_words), runs=Counter(got[k] for k in by_words), evidence=Counter(evidence.get(k, "no run") for k in by_words)),
                    each_run=[Counter(states[k][r] for k in evidence if evidence[k] == "in scope") for r in (0, 1)])
        out |= dict(claims_with_a_result=len(evidence), same_claims=dict(before=same(was), words=same(words), evidence=same(evidence)),
                    verdict_by_result={r: Counter(evidence[k] for k in evidence if got[k] == r) for r in set(got.values())},
                    rule_hidden=Counter(evidence[k] for k in hidden), rule_all=Counter(evidence[k] for k in rule),
                    confirmed_hidden=len(sure), confirmed_hidden_reproduced=sum(got[k] == "reproduced" for k in sure),
                    judges_agree={a: sum(p["opus"]["real"] == p["codex"]["real"] for p in v.values()) for a, v in
                                  (("evidence", said), ("words", {k: v for k, v in judged(study, folder, "words").items() if k in said}))})
    return out


if __name__ == "__main__":
    os.umask(0o077)
    study, folder = (Path(p).resolve() for p in sys.argv[2:4])
    if sys.argv[1] == "all":
        print(json.dumps(stage_two(study, folder, sys.argv[4]), indent=1, sort_keys=True))
    else:
        score = stage_one if sys.argv[1] == "known" else flip
        print(json.dumps({w: score(study, folder, w) for w in WRITERS}, indent=1))

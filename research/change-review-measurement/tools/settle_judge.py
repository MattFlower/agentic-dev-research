"""Judge the claims with and without the result of running them. Only `run` contacts a provider.

usage: settle_judge.py plan|run STUDY EVAL words
       settle_judge.py plan|run STUDY EVAL evidence WRITER
"""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

from coverage_trial import git, quoted
from repeat_judge import answers, ask
from settle_trial import rows, sessions
from unaided_trial import DATA, read

SIZE = dict(words=12, evidence=6)
JUDGE = """Someone reviewed a code change and made the claims below. Decide what each one is. `head/` holds the code with the change. `base/` holds it as it was before. The request and the change follow the claims.
{evidence}
For each claim read the code in both versions and answer four questions with "yes", "no" or "unsure".

`happens`: does the code in `head/` do what the claim says, in the situation it describes?

`reachable`: can the program get into that situation when someone or something uses it? Count any input, setting, timing, restart, failure or action by its operator that the program accepts or can meet. Answer "no" only when the code or its documented setup rules the situation out.

`wrong`: is that result wrong? Judge by the request, by the rules and documents in the repository, and by what its users would plainly expect. When the request names some cases, a neighboring case counts if its purpose covers it. Answer "no" for a matter of taste, for a missing test, and for a result that something written says is intended.

`cause`: where does it come from? This one has its own answers.
- "change": `base/` did not do this in that situation, or nobody could reach it there.
- "asked": `base/` did it already, and the request asks this change to deal with it.
- "before": `base/` did it already, and the request does not ask for that.
- "unsure"

How likely, common, serious or costly it is plays no part in any answer. "Unrealistic", "harmless" and "moderate" are not reasons: a small or rare failure that can happen is still a failure. Trace the code. Do not take a claim's word for anything, and do not guess from how it is worded. Do not change files or run tests.

Return one JSON object and nothing else, with one answer for every key:
{{"answers":[{{"key":"B1","happens":"yes","reachable":"yes","wrong":"yes","cause":"change","why":"one sentence naming the code you traced"}}]}}
""" + DATA
EVIDENCE = """
Someone also wrote a test for each claim. `test` is its source. It ran three times in each version. `results` has the outcome of each run and the end of the output: `observed` is what the program did and `correct` is what the author of the test expected. "wrong" means the two differ, "right" that they are equal, and "absent" that the test found no such situation in that version.

Take what a run printed as fact, but check the test. Does it take the program's own code through the situation the claim describes, or does it fake the part that matters or set up a state the program cannot reach? `correct` is only the author's opinion, so decide `wrong` yourself. If the test does not test the claim, answer from the code.
"""


def tested(study, folder, stage, writer):
    """The final test and its runs, by change and place in `rows`."""
    out = {}
    for job in sessions(study, folder, stage):
        path = study / "settle" / f"{stage}-{writer}" / (job["label"] + ".json")
        runs = read(path.with_suffix(".runs")) if path.with_suffix(".runs").exists() else {}
        files = read(path)["files"]
        for key, i in job["claims"].items():
            if key in runs:
                out[job["name"], i] = dict(test=files[key], runs=runs[key])
    return out


def result(runs):
    """reproduced, older, not happening or no result, from the three runs of each version."""
    head, base = (set(runs[s]["outcomes"]) for s in ("head", "base"))
    if head == {"right"}:
        return "not happening"
    if head == {"wrong"} and base == {"wrong"}:
        return "older"
    if head == {"wrong"} and len(base) == 1 and base <= {"right", "absent"}:
        return "reproduced"
    return "no result"


def work(study, folder, arm, writer=None):
    cohort, table, todo = {r["name"]: r for r in read(study / "cohort.json")}, rows(study, folder), []
    have = tested(study, folder, "all", writer) if arm == "evidence" else {}
    for name, found in table.items():
        case = cohort[name]
        picked = [i for i in range(len(found)) if arm == "words" or (name, i) in have and result(have[name, i]["runs"]) != "no result"]
        diff = git(study / "repo.git", "diff", case["base"], case["head"], "--", ".", ":(exclude)evals")
        parts = -(-len(picked) // SIZE[arm])
        for part in range(parts):
            keys = {f"B{n}": i for n, i in enumerate(picked[part::parts], 1)}
            body = []
            for k, i in keys.items():
                row = dict(key=k, file=found[i]["file"], line=found[i]["line"], title=found[i]["title"], claim=found[i]["failureScenario"])
                if arm == "evidence":
                    row |= dict(test=have[name, i]["test"], results={s: dict(outcomes=v["outcomes"], output=v["output"][-2500:]) for s, v in have[name, i]["runs"].items()})
                body.append(row)
            text = JUDGE.format(evidence=EVIDENCE if arm == "evidence" else "") + "\n# Claims\n\n" + json.dumps(body, indent=1) \
                + "\n\n# The request\n\n" + quoted(case["prompt"]) + "\n# The change\n\n```\n" + diff + "```\n"
            todo += [(name, part, agent, text, keys, case) for agent in ("opus", "codex")]
    return todo


def real(g):
    said = {g["happens"], g["reachable"], g["wrong"]}
    return "no" if "no" in said else "yes" if said == {"yes"} else "unsure"


def judged(study, folder, arm, writer=None):
    """Each judge's answer for each claim."""
    out, target = {}, study / "settle" / ("judge-" + "-".join(filter(None, (arm, writer))))
    for name, part, agent, text, keys, case in work(study, folder, arm, writer):
        got = answers(ask(target / f"{name}-{part}-{agent}.json", agent, text, study, case)["reply"])
        if {g["key"] for g in got} != set(keys) or len(got) != len(keys):
            raise ValueError("Unusable judgement")
        for g in got:
            out.setdefault((name, keys[g["key"]]), {})[agent] = g | dict(real=real(g))
    return out


if __name__ == "__main__":
    os.umask(0o077)
    study, folder = (Path(p).resolve() for p in sys.argv[2:4])
    arm, writer = sys.argv[4], (sys.argv[5:] or [None])[0]
    target = study / "settle" / ("judge-" + "-".join(filter(None, (arm, writer))))
    target.mkdir(parents=True, exist_ok=True)
    todo = work(study, folder, arm, writer)
    if sys.argv[1] == "plan":
        sums = [(n, p, a, sha256(t.encode()).hexdigest()) for n, p, a, t, *_ in todo]
        print(json.dumps(dict(arm=arm, calls=len(todo), claims=sum(len(j[4]) for j in todo) // 2, sha256=sha256(json.dumps(sums).encode()).hexdigest())))
    else:
        with ThreadPoolExecutor(max_workers=8) as pool:
            got = list(pool.map(lambda j: ask(target / f"{j[0]}-{j[1]}-{j[2]}.json", j[2], j[3], study, j[5]), todo))
        print(json.dumps(dict(done=sum(g is not None for g in got), of=len(got))))

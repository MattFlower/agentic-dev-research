"""Are the bugs a review raised real, and did the change cause them? Only `run` contacts a provider.

usage: repeat_judge.py plan|run|report STUDY EVAL
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from coverage_trial import AGENTS, NO_MEMORY, decode, git, quoted
from repeat_match import READERS, SHOWN, clusters, job, pairs, same, state
from unaided_trial import DATA, read

SIZE = 12
JUDGE = """Someone reviewed a code change and made the claims below. Decide what each one is. `head/` holds the code with the change. `base/` holds it as it was before. The request and the change follow the claims.

For each claim read the code in both versions and answer two questions.

`real`: does the code in `head/` do what the claim says for the input or state it describes, and is that wrong? Judge wrong by the request, by the rules and documents in the repository, and by what its users would plainly expect. Severity does not matter: a small bug is still real. Answer "yes", "no" or "unsure". Answer "no" for a matter of taste, for a missing test, and for behavior that something written says is intended.

`cause`: where does the wrong behavior come from?
- "change": `base/` did not do this for that input or state, or nobody could reach it there.
- "asked": `base/` did it already, and the request asks this change to deal with it.
- "before": `base/` did it already, and the request does not ask for that.
- "unsure"

Trace the code. Do not take a claim's word for anything, and do not guess from how it is worded. Do not change files or run tests.

Return one JSON object and nothing else, with one answer for every key:
{"answers":[{"key":"B1","real":"yes","cause":"change","why":"one sentence naming the code you traced"}]}
""" + DATA


def bugs(study, folder):
    """One finding for each bug raised in the shipped set, and what each run did with it."""
    out = {}
    for kind, name, runs in pairs(study, folder):
        if kind == "shipped":
            keys, _ = job(kind, name, runs)
            said = [same(read(study / "repeat" / f"{kind}-{name}-{m}.json")["reply"], keys) for m in READERS]
            rows = []
            for bug in clusters(keys, said[0] & said[1]):
                lead = min((f for _, f in bug), key=lambda f: (f["tier"] not in SHOWN, f["title"]))
                rows.append(dict(finding=lead, runs=[state(bug, 0), state(bug, 1)],
                                 hidden_as=sorted({str(f.get("withheldAs") or f["tier"]) for _, f in bug if f["tier"] not in SHOWN})))
            Random("judge-" + name).shuffle(rows)
            out[name] = rows
    return out


def work(study, folder):
    table, todo = {r["name"]: r for r in read(study / "cohort.json")}, []
    for name, rows in bugs(study, folder).items():
        case = table[name]
        diff = git(study / "repo.git", "diff", case["base"], case["head"], "--", ".", ":(exclude)evals")
        parts = -(-len(rows) // SIZE)
        for part in range(parts):
            keys = {f"B{i}": i for i in range(part, len(rows), parts)}
            body = [dict(key=k, file=rows[i]["finding"]["file"], line=rows[i]["finding"]["line"], title=rows[i]["finding"]["title"],
                         claim=rows[i]["finding"]["failureScenario"]) for k, i in keys.items()]
            text = JUDGE + "\n# Claims\n\n" + json.dumps(body, indent=1) + "\n\n# The request\n\n" + quoted(case["prompt"]) \
                + "\n# The change\n\n```\n" + diff + "```\n"
            todo += [(name, part, agent, text, keys, case) for agent in ("opus", "codex")]
    return todo


def ask(path, agent, text, study, case):
    digest = sha256(text.encode()).hexdigest()
    if not path.exists():
        env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "TEMPEST_"))}
        with TemporaryDirectory(dir="/private/tmp", prefix="judge-", ignore_cleanup_errors=True) as tmp:
            cwd = Path(tmp).resolve()
            for side in ("base", "head"):
                (cwd / side).mkdir()
                tree = subprocess.Popen(["git", "-C", study / "repo.git", "archive", case[side], "--", ".", ":(exclude)evals"], stdout=subprocess.PIPE)
                subprocess.run(["tar", "-xf", "-", "-C", cwd / side], stdin=tree.stdout, check=True)
            command = AGENTS[agent] if agent == "opus" else [*AGENTS[agent][:-1], NO_MEMORY, "-"]
            start = time.monotonic()
            proc = subprocess.run(command, cwd=cwd, env=env, input=text, text=True, capture_output=True, timeout=1800)
        reply, ran, cost = decode(agent, proc.stdout)
        if proc.returncode or reply is None:
            path.with_suffix(".err").write_text(proc.stdout[-6000:] + proc.stderr[-4000:])
            return None
        path.write_text(json.dumps(dict(sha256=digest, seconds=round(time.monotonic() - start, 1), cwd=str(cwd), reply=reply, ran=ran, **cost)))
    data = read(path)
    if data["sha256"] != digest:
        raise ValueError("Reply to a different prompt: " + path.name)
    return data


def answers(text):
    """The one JSON object in a reply. Prose or a code fence around it is allowed."""
    return json.loads(text[text.index("{", max(0, text.find('{"answers"'))):text.rindex("}") + 1])["answers"]


def verdict(a, b):
    """What two judges make of one bug."""
    if a["real"] == b["real"] == "no":
        return "not a bug"
    if a["real"] == b["real"] == "yes":
        if a["cause"] == b["cause"] == "before":
            return "out of scope"
        if "before" not in (a["cause"], b["cause"]) and "unsure" not in (a["cause"], b["cause"]):
            return "in scope"
    return "unsettled"


def report(study, folder, out):
    rows, said = bugs(study, folder), {}
    for name, part, agent, text, keys, case in work(study, folder):
        got = answers(ask(out / f"{name}-{part}-{agent}.json", agent, text, study, case)["reply"])
        if {g["key"] for g in got} != set(keys) or len(got) != len(keys):
            raise ValueError("Unusable judgement")
        for g in got:
            said.setdefault((name, keys[g["key"]]), {})[agent] = g
    table, single, change, agreed = {}, {}, {}, Counter()
    for (name, i), pair in said.items():
        row = rows[name][i]
        n = row["runs"].count("shown")
        group = ("hidden", "shown once", "shown twice")[n]
        what = verdict(pair["opus"], pair["codex"])
        table.setdefault(group, Counter())[what] += 1
        if n == 0:
            table.setdefault("hidden as " + "/".join(row["hidden_as"]), Counter())[what] += 1
        if what == "in scope":
            agreed.update(["all", *(f"run {r + 1} {s}" for r, s in enumerate(row["runs"]))])
            agreed["shown by both"] += n == 2
            agreed["shown by either"] += n > 0
            agreed["raised by both"] += "never raised" not in row["runs"]
        change.setdefault(name, {}).setdefault("shown" if n else "hidden", Counter())[what] += 1
        for agent, g in pair.items():
            single.setdefault(agent, {}).setdefault("shown" if n else "hidden", Counter())[g["real"] + "/" + g["cause"]] += 1
    return dict(bugs=len(said), verdicts=table, each_judge=single, by_change=change, agreed_in_scope=agreed,
                agree_real=sum(p["opus"]["real"] == p["codex"]["real"] for p in said.values()),
                agree_cause=sum(p["opus"]["cause"] == p["codex"]["cause"] for p in said.values()))


if __name__ == "__main__":
    os.umask(0o077)
    study, folder = (Path(p).resolve() for p in sys.argv[2:4])
    target = study / "repeat/judge"
    target.mkdir(exist_ok=True)
    if sys.argv[1] == "report":
        print(json.dumps(report(study, folder, target), indent=1, sort_keys=True))
    else:
        todo = work(study, folder)
        if sys.argv[1] == "plan":
            rows = [(n, p, a, sha256(t.encode()).hexdigest()) for n, p, a, t, *_ in todo]
            print(json.dumps(dict(calls=len(rows), bugs=sum(len(v) for v in bugs(study, folder).values()), sha256=sha256(json.dumps(rows).encode()).hexdigest())))
        else:
            with ThreadPoolExecutor(max_workers=10) as pool:
                got = list(pool.map(lambda j: ask(target / f"{j[0]}-{j[1]}-{j[2]}.json", j[2], j[3], study, j[5]), todo))
            print(json.dumps(dict(done=sum(g is not None for g in got), of=len(got))))

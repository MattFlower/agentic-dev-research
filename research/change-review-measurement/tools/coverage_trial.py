"""A review pass that starts from what the request governs. Only `run` and `read` contact a provider.

usage: coverage_trial.py plan|run|read|report STUDY STAGE   (STAGE is dev or new)
STUDY is the unaided study's private folder. Replies go to STUDY/coverage/STAGE.
"""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from unaided_checks import CHECKS
from unaided_trial import DATA, DEFECTS, READ, READERS, TOOLS, answer, read

CODEX = ["codex", "exec", "--sandbox", "read-only", "--skip-git-repo-check", "--ephemeral", "--json",
         "-m", "gpt-6.2-astra", "-c", 'model_reasoning_effort="medium"', "-"]
AGENTS = dict(codex=CODEX, opus=TOOLS)
NO_MEMORY = "--no-read-memories"  # stage 2 only; stage 1 ran without it
MAX_DIFF = 240_000

COVER = """
# How to look

Work in this order.

1. List the behaviors this change is responsible for: what the request asks for, what it says must stay true, and what the repository's rules require of code like this. State each as something that must happen, or must never happen, for someone using the program.
2. For each behavior, find every place that decides it or carries it out. Search the whole repository and not only the changed files: other entry points, commands, scripts, background work, saved state that is read back later, and other clients of the same data. A behavior the request states without an exception applies in all of them.
3. For each behavior and place, pick the situation most likely to break it and trace that through the code as it is now. Do not stop at the situation the change was written for. Consider something decided earlier that has changed since, a restart or a second attempt, a value that is missing, cleared or inherited, and a setup the program supports but its tests do not use.

Report a finding for each one that goes wrong. Do not leave one out because the situation is unusual or the code is outside the diff.
"""
LISTED = """
Add one more key to that JSON object, `behaviors`, with at most 25 entries, the ones you judged most likely to go wrong first:
"behaviors": [{"behavior": "", "place": "file or entry point", "situation": "", "result": "holds, broken or unclear"}]
"""
READ_LIST = """Someone listed the behaviors a code change is responsible for and planned to test each one. `defects` lists defects known to be in that change.

For each defect list every entry that would expose it if that entry were tested properly: the entry covers the behavior that goes wrong, in the place where it goes wrong. An entry about the same area that could pass while the defect remains does not count. Ignore the result recorded in an entry. Many defects have no matching entry.

Return one JSON object and nothing else, with every defect key and a list of entry ids, such as
{"D1":["E2"],"D2":[]}.
""" + DATA


def strings(study):
    """Change Review's own wording, from the pinned Tempest source."""
    text = (study / "tempest-src/crates/tempest-core/src/change_review/prompt.rs").read_text()
    output = re.search(r'const OUTPUT: &str = r#"(.*?)"#;', text, re.S)[1]
    opening = re.search(r'fn preamble.*?String::from\(\s*"(.*?)",\s*\);', text, re.S)[1]
    opening = re.sub(r"\\n\\\n\s*", "\n", opening).replace("\\n", "\n")
    output = output.replace(" (the numbers in the left column above)", "")
    if "\\" in opening or "adversarial" not in opening or "failure_scenario" not in output:
        raise ValueError("Tempest's prompt moved")
    return opening, output


def git(repo, *args):
    return subprocess.check_output(["git", "-C", repo, *args], text=True)


def quoted(text):
    return "".join(f"> {line}\n" for line in text.splitlines())


def prompt(study, case, arm):
    opening, output = strings(study)
    repo, base, head = study / "repo.git", case["base"], case["head"]
    text = opening + "# What the change is for\n\nThe request, in the words of whoever asked for the change. " \
        "It says what the change must do. It is not evidence that the change does it.\n\n" + quoted(case["prompt"][:16_000])
    text += "\n# The repository's rules\n\nAs they were before this change. A rule the change itself adds or edits does not count.\n"
    for name in ("CLAUDE.md", "AGENTS.md"):
        shown = subprocess.run(["git", "-C", repo, "show", f"{base}:{name}"], capture_output=True, text=True)
        if not shown.returncode:
            text += f"\n## {name}\n\n" + quoted(shown.stdout)
    files, left = git(repo, "diff", "--name-only", base, head, "--", ".", ":(exclude)evals").split("\n")[:-1], []
    diff = ""
    for name in files:
        part = git(repo, "diff", base, head, "--", name)
        if len(diff) + len(part) > MAX_DIFF:
            left.append(name)
        else:
            diff += part
    text += f"\n# The change under review\n\nThe worktree holds the code as it is now.\n\n```\n{diff}```\n"
    if left:
        text += "\nToo long to show here, and still part of the change. Read them in the worktree: " + ", ".join(left) + ".\n"
    return text + (COVER if arm == "cover" else "") + "\n" + output + (LISTED if arm == "cover" else "")


def cases(study, stage):
    if stage == "dev":
        return {r["name"]: r for r in read(study / "cohort.json")}
    return {r["name"]: r for r in read(study / "coverage/new-cohort.json")}


def plan(study, stage):
    arms = [(a, "cover") for a in AGENTS] if stage == "dev" else read(study / "coverage/new-arms.json")
    return [(name, agent, arm, prompt(study, case, arm)) for name, case in cases(study, stage).items() for agent, arm in arms]


def checkout(study, case, cwd):
    """The two versions as two commits, without the answers or any later history."""
    cwd.mkdir()
    for i, sha in enumerate((case["base"], case["head"])):
        if i:
            subprocess.run(["git", "-C", cwd, "rm", "-rq", "--ignore-unmatch", "."], check=True)
        else:
            subprocess.run(["git", "-C", cwd, "init", "-q"], check=True)
            for key, value in (("gc.auto", "0"), ("maintenance.auto", "false"), ("core.fsmonitor", "false")):
                subprocess.run(["git", "-C", cwd, "config", key, value], check=True)
        tree = subprocess.Popen(["git", "-C", study / "repo.git", "archive", sha, "--", ".", ":(exclude)evals"], stdout=subprocess.PIPE)
        subprocess.run(["tar", "-xf", "-", "-C", cwd], stdin=tree.stdout, check=True)
        subprocess.run(["git", "-C", cwd, "add", "-A", "-f"], check=True)
        subprocess.run(["git", "-C", cwd, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", ["base", "change"][i],
                        "--allow-empty", "--no-verify"], check=True)


def decode(agent, out):
    rows = [json.loads(v) for v in out.splitlines() if v.startswith("{")]
    if agent == "codex":
        done = [r["item"] for r in rows if r.get("type") == "item.completed"]
        said = [i["text"] for i in done if i.get("type") == "agent_message"]
        ran = [i.get("command", "") for i in done if i.get("type") == "command_execution"]
        usage = next((r.get("usage") for r in rows[::-1] if r.get("type") == "turn.completed"), None)
        return (said[-1] if said and usage else None), ran, dict(tokens=usage)
    result = next((r for r in rows[::-1] if r.get("type") == "result"), {})
    ran = [json.dumps(b["input"]) for r in rows if r.get("type") == "assistant" for b in r["message"]["content"] if b.get("type") == "tool_use"]
    return (None if result.get("is_error", True) else result["result"]), ran, dict(usd=result.get("total_cost_usd"))


def call(path, agent, text, study=None, case=None):
    digest = sha256(text.encode()).hexdigest()
    if not path.exists():
        env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "TEMPEST_"))}
        with TemporaryDirectory(dir="/private/tmp", prefix="change-", ignore_cleanup_errors=True) as tmp:
            cwd = Path(tmp).resolve() / "repo"
            checkout(study, case, cwd) if case else cwd.mkdir()
            command = AGENTS.get(agent) or READERS[agent]
            if agent == "codex" and path.parent.name == "new":
                command = [*command[:-1], NO_MEMORY, "-"]
            start = time.monotonic()
            proc = subprocess.run(command, cwd=cwd, env=env, input=text, text=True, capture_output=True, timeout=1800)
            seconds = round(time.monotonic() - start, 1)
        reply, ran, cost = decode(agent, proc.stdout)
        if proc.returncode or reply is None:
            path.with_suffix(".err").write_text(proc.stdout[-6000:] + proc.stderr[-4000:])
            return None
        path.write_text(json.dumps(dict(sha256=digest, seconds=seconds, cwd=str(cwd), reply=reply, ran=ran, **cost)))
    data = read(path)
    if data["sha256"] != digest:
        raise ValueError("Reply to a different prompt: " + path.name)
    return data


def parsed(data):
    """The reply's list and findings, numbered. Text before the JSON object is allowed, as Change Review allows it."""
    text = data["reply"]
    try:
        obj = json.loads(text[text.index("{"):text.rindex("}") + 1])
        rows = obj["findings"], obj.get("behaviors", [])
    except (ValueError, KeyError):
        obj = answer(text) or {}
        rows = obj.get("findings"), obj.get("behaviors", [])
    if not isinstance(rows[0], list):
        return None
    found = [dict(id=f"F{i}", file=f.get("file"), line=f.get("line"), title=f.get("title"), failure=f.get("failure_scenario"))
             for i, f in enumerate(rows[0], 1)]
    listed = [dict(id=f"E{i}", behavior=b.get("behavior"), place=b.get("place"), situation=b.get("situation"), result=b.get("result"))
              for i, b in enumerate(rows[1], 1)]
    return dict(findings=found, behaviors=listed, raw=rows[0])


def defects(study, name, case):
    """Required defects recorded for a snapshot, by a short key."""
    dev = {c["id"]: c for c in read(study / "dev.json")["cases"]}
    keep = ("file", "lines", "summary")
    names = [n for n, c in CHECKS.items() if name == c.defective or name in c.also]
    if names:
        return {n: {k: dev[DEFECTS[n][0]]["defects"][DEFECTS[n][1]][k] for k in keep} for n in names}
    if case["kind"] != "real":
        return {}
    return {f"{name}-{i}": {k: d[k] for k in keep} for i, d in enumerate(dev[case["case"]]["defects"]) if d.get("required")}


def reading(study, stage, out, jobs):
    todo, table = [], cases(study, stage)
    for name, agent, arm, text in jobs:
        known, path = defects(study, name, table[name]), out / f"{name}-{agent}-{arm}.json"
        if not known or not path.exists():
            continue
        reply = parsed(read(path))
        if reply is None:
            continue
        keys = {f"D{i}": n for i, n in enumerate(known, 1)}
        body = dict(request=table[name]["prompt"], defects={k: known[n] for k, n in keys.items()})
        for model in READERS:
            stem = f"{name}-{agent}-{arm}-{model}"
            todo.append((out / "read" / (stem + "-findings.json"), model, READ + json.dumps(dict(body, claims=reply["findings"])), keys))
            if reply["behaviors"]:
                todo.append((out / "read" / (stem + "-list.json"), model, READ_LIST + json.dumps(dict(body, entries=reply["behaviors"])), keys))
    return todo


def report(study, stage, out, jobs):
    table, rows, marks = cases(study, stage), {}, {}
    for path, model, text, keys in reading(study, stage, out, jobs):
        obj = answer(call(path, model, text)["reply"]) if path.exists() else None
        if not obj or set(obj) != set(keys):
            raise ValueError("Unusable reader reply: " + path.name)
        stem, kind = path.stem.removesuffix("-" + path.stem.rsplit("-", 1)[1]).removesuffix("-" + model), path.stem.rsplit("-", 1)[1]
        for key, defect in keys.items():
            marks.setdefault((stem, defect), {}).setdefault(kind, []).append(set(obj[key]))
    for name, agent, arm, text in jobs:
        path = out / f"{name}-{agent}-{arm}.json"
        data = read(path) if path.exists() else None
        reply = parsed(data) if data else None
        row = dict(status="ok" if reply else "missing" if not data else "invalid", kind=table[name]["kind"])
        if reply:
            row.update(findings=len(reply["findings"]), listed=len(reply["behaviors"]), seconds=data["seconds"], usd=data.get("usd"),
                       outside=sum(any(p in c for p in ("/Users/", "/private/tmp/ordinary", "~/")) for c in
                                   (c.replace(data["cwd"], "") for c in data["ran"])),
                       defects={d: {k: sorted(set.intersection(*v)) for k, v in marks[f"{name}-{agent}-{arm}", d].items()}
                                | dict(agree=all(bool(v[0]) == bool(v[1]) for v in marks[f"{name}-{agent}-{arm}", d].values()))
                                for d in defects(study, name, table[name])})
        rows.setdefault(f"{agent}-{arm}", {})[name] = row
    return rows


if __name__ == "__main__":
    os.umask(0o077)
    action, folder, which = sys.argv[1], Path(sys.argv[2]).resolve(), sys.argv[3]
    target = folder / "coverage" / which
    (target / "read").mkdir(parents=True, exist_ok=True)
    work = plan(folder, which)
    if action == "plan":
        rows = [(n, a, r, sha256(t.encode()).hexdigest()) for n, a, r, t in work]
        print(json.dumps(dict(calls=len(rows), longest=max(len(t) for *_, t in work), sha256=sha256(json.dumps(rows).encode()).hexdigest())))
    elif action == "run":
        with ThreadPoolExecutor(max_workers=12) as pool:
            got = list(pool.map(lambda j: call(target / f"{j[0]}-{j[1]}-{j[2]}.json", j[1], j[3], folder, cases(folder, which)[j[0]]), work))
        print(json.dumps(dict(done=sum(g is not None for g in got), of=len(work))))
    elif action == "read":
        with ThreadPoolExecutor(max_workers=8) as pool:
            got = list(pool.map(lambda j: call(j[0], j[1], j[2]), reading(folder, which, target, work)))
        print(json.dumps(dict(done=sum(g is not None for g in got), of=len(got))))
    else:
        print(json.dumps(report(folder, which, target, work), indent=1, sort_keys=True))

"""Settle review claims by running them. `run` contacts a provider; `rerun` only runs the saved tests.

usage: settle_trial.py plan|run|rerun STUDY EVAL STAGE WRITER   (STAGE is known, all or again; WRITER is opus or codex)
A writer reads both versions and writes one test per claim. Its tests run only here, in a sandbox with no network,
on clean copies that it cannot reach. Results go to STUDY/settle/STAGE-WRITER.
"""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
from random import Random
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import BoundedSemaphore, Event, Thread
import time

from coverage_trial import MAX_DIFF, decode, git, quoted
from repeat_judge import bugs
from unaided_checks import CHECKS, HERE, fixed
from unaided_trial import DATA, MODEL, read

SIZE, REPEATS = 4, 3
SLOTS = BoundedSemaphore(8)
WRITERS = dict(
    opus=["claude", "-p", "--output-format", "stream-json", "--verbose", "--restricted", "--permission-mode", "dontAsk",
          "--tools", "Read,Grep,Glob,Write,Edit,Bash", "--allowedTools", "Read,Grep,Glob,Edit(/{cwd}/repro/**),Bash(./try *)", *MODEL],
    codex=["codex", "exec", "--sandbox", "workspace-write", "--ignore-user-config", "--skip-git-repo-check", "--ephemeral", "--json",
           "--no-read-memories", "-m", "gpt-6.2-astra", "-c", 'model_reasoning_effort="medium"', "-"])

WRITE = """Someone reviewed a code change and made the claims below. Settle each claim by running the code.

`head/` holds the code with the change and `base/` the code before it. Read both, but do not edit them. The request and the change follow the claims.

For each claim write one test file, `repro/<key>.test.ts`, and run it with `./try <key>`, for example `./try B1`. That puts the file into `test/` in a clean copy of each version, runs it there with `bun test` and prints both results. Import as the other files in `test/` do. A test has no network, can write only below `os.tmpdir()`, and has `git`. Run nothing else.

The test sets up the situation the claim describes, takes the program's own code through it, and prints one line:

console.log("REPRO " + JSON.stringify({ observed, correct }));

`observed` is what the program did. Take it from the running code and never write it by hand. `correct` is what the program must do in that situation. Use a small value that shows the difference, such as a boolean, a count or a short string. If the two are equal, the claimed failure does not happen.

- Take `correct` from the request, from the repository's documents and rules, or from what its users plainly expect. What `head/` does is not a reason, and neither is what `base/` did.
- Reach the situation the way the program would: through its commands, its HTTP API, its own functions, its UI components or a file that a user edits. Do not put it in a state it cannot get into. Fake only what is outside the program, such as the network, the clock, a model or another command.
- The same file runs in both versions. If the situation cannot exist in `base/` at all, print `REPRO {"absent":"what is missing"}` there. Find that out in the test by looking for the missing part, not by asking which version it is. If `base/` reaches the same situation another way, use that way.
- Try hard to make the claimed failure happen before you decide that it does not. When it does not, leave the test that shows the right result in the claimed situation. Both answers are equally useful.
- How serious, likely or common the situation is does not matter.
- Some claims cannot be settled by running anything, such as one about the size of the change. Say so and write no test.

End with one JSON object and nothing after it, with one entry for every key:
{"claims":[{"key":"B1","result":"happens","situation":"one sentence","why":"one sentence naming what makes \\"correct\\" correct"}]}
`result` is "happens", "does not happen", "cannot run" or "gave up".
""" + DATA

TRY = """#!/bin/sh
case "$1" in B[0-9]|B[0-9][0-9]) ;; *) echo "usage: ./try B1"; exit 2 ;; esac
[ -f "repro/$1.test.ts" ] || { echo "repro/$1.test.ts does not exist"; exit 2; }
: > ".queue/$1.$$.req"
i=0
while [ ! -f ".queue/$1.$$.out" ]; do
  sleep 0.5; i=$((i + 1))
  [ $i -gt 560 ] && { echo "The run did not finish."; exit 1; }
done
cat ".queue/$1.$$.out"
"""


def tree(study, sha, dest, fix=None, deps=True):
    dest.mkdir(parents=True)
    out = subprocess.Popen(["git", "-C", study / "repo.git", "archive", sha, "--", ".", ":(exclude)evals"], stdout=subprocess.PIPE)
    subprocess.run(["tar", "-xf", "-", "-C", dest], stdin=out.stdout, check=True)
    if out.wait():
        raise ValueError("No such version: " + sha)
    for path, edits in (fix or {}).items():
        (dest / path).write_text(fixed((dest / path).read_text(), edits))
    if deps:
        key = sha256((dest / "package.json").read_bytes() + (dest / "bun.lock").read_bytes()).hexdigest()[:12]
        (dest / "node_modules").symlink_to(study / "deps" / key / "node_modules")
    return dest


def outcome(text, code):
    """What a run showed: wrong, right, absent, or broken when the test printed no single answer."""
    said = re.findall(r"^REPRO (\{.*\})\s*$", text, re.M)
    try:
        values = [json.loads(s) for s in said]
    except ValueError:
        return "broken"
    if code or not values or any(v != values[0] for v in values):
        return "broken"
    value = values[0]
    if set(value) == {"absent"}:
        return "absent"
    if set(value) != {"observed", "correct"}:
        return "broken"
    return "right" if value["observed"] == value["correct"] else "wrong"


def execute(case, source, key):
    """One run of one test in the sandbox. The sandbox lets it write nowhere but its own temporary folder."""
    bun = Path(shutil.which("bun")).resolve()
    deps = (case / "node_modules").resolve()
    name = f"repro-{key}-{os.urandom(4).hex()}.test.ts"
    with TemporaryDirectory(dir=case.parent, prefix="temp-", ignore_cleanup_errors=True) as tmp, SLOTS:
        temp = Path(tmp).resolve()
        command = ["/usr/bin/sandbox-exec", "-f", HERE / "unaided/checks.sb"]
        for k, value in dict(TEMP=temp, CASE=case, RUNTIME=bun, DEPS=deps, DEPS_PARENT=deps.parent).items():
            command += ["-D", f"{k}={value}"]
        (case / "test" / name).write_text(source)
        try:
            proc = subprocess.run([*command, bun, "test", "--timeout", "60000", f"./test/{name}"], cwd=case, text=True, errors="replace",
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=150,
                                  env=dict(HOME=str(temp), TMPDIR=str(temp), NO_COLOR="1", PATH="/opt/homebrew/bin:/usr/bin:/bin"))
            text, code = proc.stdout, proc.returncode
        except subprocess.TimeoutExpired as late:
            text, code = (late.stdout or b"").decode(errors="replace") + "\nTimed out.", 1
        finally:
            (case / "test" / name).unlink()
    text = text.replace(str(temp), "<tmp>").replace(str(case), case.name).replace(name, f"repro-{key}.test.ts")
    return outcome(text, code), text


def broker(cwd, trees, log, done):
    """Runs a test each time the writer calls ./try."""
    queue, seen = cwd / ".queue", set()
    while not done.is_set():
        for req in sorted(queue.glob("*.req")):
            if req.name in seen:
                continue
            seen.add(req.name)
            key, path = req.name.split(".")[0], cwd / "repro" / f"{req.name.split('.')[0]}.test.ts"
            source = "" if path.is_symlink() else path.read_text()
            with ThreadPoolExecutor(max_workers=2) as pool:
                got = dict(zip(trees, pool.map(lambda t: execute(t, source, key), trees.values())))
            log.append(dict(key=key, source=source, outcomes={k: v[0] for k, v in got.items()}))
            text = "\n".join(f"== {side}: {what}\n{out[-3500:]}" for side, (what, out) in got.items())
            part = queue / (req.name[:-4] + ".part")
            part.write_text(text)
            part.rename(part.with_suffix(".out"))
        time.sleep(0.2)


def rows(study, folder):
    """The judged bugs of each change, in the order repeat_judge.py gave them."""
    return {name: [r["finding"] for r in v] for name, v in bugs(study, folder).items()}


def known(study, folder):
    """For each recorded defect that a review raised: the change, the bug's place in `rows` and the corrected version."""
    cohort, table = {r["name"]: r for r in read(study / "cohort.json")}, rows(study, folder)
    out = []
    for defect, check in CHECKS.items():
        for name in (check.defective, *check.also):
            matched = set()
            for run in "12":
                got = read(study / f"readers-{run}.json").get(defect, {}).get(name, {})
                ids = set.intersection(*map(set, got.values())) if got else set()
                report = read(study / "reviews" / run / (cohort[name]["id"] + ".json"))["findings"]
                matched |= {(f["title"], f["failureScenario"]) for f in report if f["id"] in ids}
            hits = [i for i, f in enumerate(table[name]) if (f["title"], f["failureScenario"]) in matched]
            if hits:
                out.append((defect, name, hits[0], check.corrected, check.fix))
    return out


def sessions(study, folder, stage):
    """What each writer session gets: a name, two versions, the request and numbered claims."""
    cohort, table, out = {r["name"]: r for r in read(study / "cohort.json")}, rows(study, folder), []
    def add(label, name, versions, picked, fix=None):
        picked = sorted(picked, key=lambda i: (table[name][i]["file"], i))
        parts = -(-len(picked) // SIZE)
        for part in range(parts):
            some = picked[part * len(picked) // parts:(part + 1) * len(picked) // parts]
            out.append(dict(label=f"{label}-{part}", name=name, base=versions["base"], head=versions["head"], fix=fix, prompt=cohort[name]["prompt"],
                            claims={f"B{n}": i for n, i in enumerate(some, 1)}))
    if stage == "known":
        bad, good = defaultdict(list), defaultdict(list)
        for defect, name, i, corrected, fix in known(study, folder):
            bad[name].append(i)
            if name == CHECKS[defect].defective:
                good[name, corrected, json.dumps(fix)].append(i)
        for name, picked in bad.items():
            add(name + "-defective", name, cohort[name], picked)
        for (name, corrected, fix), picked in good.items():
            add(name + "-corrected", name, cohort[corrected], picked, json.loads(fix))
    else:
        for name, found in table.items():
            picked = list(range(len(found)))
            if stage == "again":
                every = [(n, i) for n, v in table.items() for i in range(len(v))]
                chosen = set(Random("settle-again").sample(every, 40))
                picked = [i for i in picked if (name, i) in chosen]
            if picked:
                add(name, name, cohort[name], picked)
    return out


def text_for(study, table, job):
    claims = [dict(key=k, file=table[job["name"]][i]["file"], title=table[job["name"]][i]["title"], claim=table[job["name"]][i]["failureScenario"])
              for k, i in job["claims"].items()]
    diff = git(study / "repo.git", "diff", job["base"], job["head"], "--", ".", ":(exclude)evals")
    if len(diff) > MAX_DIFF:
        raise ValueError("Diff too long")
    if job["fix"]:
        diff += "\n(This version also changes " + ", ".join(job["fix"]) + ". Read the file in `head/`.)\n"
    return WRITE + "\n# Claims\n\n" + json.dumps(claims, indent=1) + "\n\n# The request\n\n" + quoted(job["prompt"]) + "\n# The change\n\n```\n" + diff + "```\n"


def write(study, folder, table, writer, job, path):
    """One writer session, then its last tests run again from the start."""
    text = text_for(study, table, job)
    digest = sha256(text.encode()).hexdigest()
    if path.exists():
        if read(path)["sha256"] != digest:
            raise ValueError("Reply to a different prompt: " + path.name)
        return True
    scratch = study / "settle/scratch.noindex"
    scratch.mkdir(parents=True, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "TEMPEST_"))}
    env |= dict(BASH_DEFAULT_TIMEOUT_MS="300000", BASH_MAX_TIMEOUT_MS="300000")
    with TemporaryDirectory(dir="/private/tmp", prefix="settle-", ignore_cleanup_errors=True) as tmp, \
            TemporaryDirectory(dir=scratch, ignore_cleanup_errors=True) as own:
        cwd = Path(tmp).resolve()
        trees = {s: tree(study, job[s], Path(own).resolve() / s, job["fix"] if s == "head" else None) for s in ("head", "base")}
        for side in trees:
            tree(study, job[side], cwd / side, job["fix"] if side == "head" else None, deps=False)
        for name in ("repro", ".queue"):
            (cwd / name).mkdir()
        (cwd / "try").write_text(TRY)
        (cwd / "try").chmod(0o755)
        log, done = [], Event()
        helper = Thread(target=broker, args=(cwd, trees, log, done), daemon=True)
        helper.start()
        start = time.monotonic()
        try:
            proc = subprocess.run([a.replace("{cwd}", str(cwd)) for a in WRITERS[writer]], cwd=cwd, env=env, input=text, text=True, capture_output=True, timeout=3000)
        finally:
            done.set()
            helper.join()
        seconds = round(time.monotonic() - start, 1)
        path.with_suffix(".trace").write_text(proc.stdout)
        reply, ran, cost = decode(writer, proc.stdout)
        if proc.returncode or reply is None:
            path.with_suffix(".err").write_text(proc.stdout[-6000:] + proc.stderr[-4000:])
            return False
        files = {k: p.read_text() for k in job["claims"] if (p := cwd / "repro" / f"{k}.test.ts").is_file() and not p.is_symlink()}
    path.write_text(json.dumps(dict(sha256=digest, job={k: job[k] for k in ("label", "name", "base", "head", "claims")}, seconds=seconds,
                                    cwd=str(cwd), reply=reply, ran=ran, tries=log, files=files, **cost)))
    return True


def rerun(study, job, path):
    """The final tests on fresh copies. The recorded result is this one, not what the writer saw or said."""
    data, out = read(path), path.with_suffix(".runs")
    if out.exists() or not data["files"]:
        return
    with TemporaryDirectory(dir=study / "settle/scratch.noindex", ignore_cleanup_errors=True) as own:
        trees = {s: tree(study, job[s], Path(own).resolve() / s, job["fix"] if s == "head" else None) for s in ("head", "base")}
        result = {key: {side: [execute(case, source, key) for _ in range(REPEATS)] for side, case in trees.items()}
                  for key, source in data["files"].items()}
    out.write_text(json.dumps({k: {s: dict(outcomes=[r[0] for r in v], output=v[0][1][-6000:]) for s, v in sides.items()} for k, sides in result.items()}))


if __name__ == "__main__":
    os.umask(0o077)
    study, folder = (Path(p).resolve() for p in sys.argv[2:4])
    stage, writer = sys.argv[4:6]
    target = study / "settle" / f"{stage}-{writer}"
    target.mkdir(parents=True, exist_ok=True)
    table, todo = rows(study, folder), sessions(study, folder, stage)
    if sys.argv[1] == "plan":
        texts = [(j["label"], sha256(text_for(study, table, j).encode()).hexdigest()) for j in todo]
        print(json.dumps(dict(stage=stage, sessions=len(todo), claims=sum(len(j["claims"]) for j in todo), sha256=sha256(json.dumps(texts).encode()).hexdigest())))
    else:
        if sys.argv[1] == "run":
            with ThreadPoolExecutor(max_workers=6) as pool:
                got = list(pool.map(lambda j: write(study, folder, table, writer, j, target / (j["label"] + ".json")), todo))
            print(json.dumps(dict(done=sum(got), of=len(got))))
        ready = [j for j in todo if (target / (j["label"] + ".json")).exists()]
        with ThreadPoolExecutor(max_workers=6) as pool:
            list(pool.map(lambda j: rerun(study, j, target / (j["label"] + ".json")), ready))

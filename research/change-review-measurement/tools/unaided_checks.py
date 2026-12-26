"""Hidden behavior checks for the unaided discovery study. No provider calls.

usage: unaided_checks.py STUDY [name ...]   (STUDY holds snap/<snapshot>)
Prints each check's observations on its defective and corrected snapshots.
"""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import BoundedSemaphore

HERE = Path(__file__).resolve().parent
SLOTS = BoundedSemaphore(6)  # more at once is slower: process creation contends, and waits time out
UI = ("setup-ui.test.ts", None)


class Check:
    def __init__(self, request, defective, corrected, host, columns, question, spec, *, probe=None,
                 call="observe", before=None, fix=None, wrap=None, also=(), split=None):
        self.request, self.defective, self.corrected = request, defective, corrected
        self.host, self.columns, self.question, self.spec = host, columns, question, spec
        self.probe, self.call, self.before, self.fix = probe, call, before, fix
        self.wrap, self.also = wrap, also
        self.split = split or [""]

    def inputs(self):
        return [list(x) for x in product(*self.columns.values())]

    def expected(self):
        return [self.spec(*x) for x in self.inputs()]

    def interface(self):
        """What a reviewer is shown. It names no rule and no file."""
        return dict(inputs=self.columns, observable=self.question)


CHECKS = {
    "executable": Check(
        "399", "080b", "082c", "git-integrity.test.ts",
        {"content": ["text", "image", "opaque without NUL", "opaque with NUL"],
         "change": ["added executable", "made executable", "edited while executable"]},
        "One file with this content (a shell script, a PNG, or bytes that are not valid UTF-8 with or without "
        "a NUL) is committed with this change. Is the path reported as needing a binary allowance?",
        lambda content, change: content != "text"),
    "catalog": Check(
        "387", "057b", "057c", "routing-http.test.ts",
        {"reference": ["none", "recommended", "recommended, overridden", "operator"],
         "edit": ["remove high effort", "rename backend", "delete"]},
        "A model added at runtime supports the efforts none and high. A routing cell may name it at high effort: "
        "the recommended policy file, the same with an operator cell hiding it, or an operator cell. The operator "
        "sends this catalog edit, which is accepted or refused. Can the daemon then start again on the same "
        "database and policy file?",
        lambda reference, edit: True),
    "chat": Check(
        "396", "077b", "078c", "concierge.test.ts",
        {"exclude_origins": ["not set", "CN"], "new origin": ["US", "CN"],
         "origin edited": ["before sending", "while queued"]},
        "The only chat model starts with origin US. Its origin is edited in the catalog before the message is "
        "sent, or while the message waits for a provider slot. Is the model called?",
        lambda setting, origin, when: not (setting == "CN" and origin == "CN"), also=("076b",)),
    "queue": Check(
        "396", "077b", "078c", "evals-runner.test.ts",
        {"exclude_origins": ["not set", "CN"], "new origin": ["US", "CN"],
         "origin edited": ["before starting", "while queued"]},
        "An eval trial names one model that starts with origin US. Its origin is edited in the catalog before "
        "the eval starts, or while the trial waits for a provider slot. Is the model called?",
        lambda setting, origin, when: not (setting == "CN" and origin == "CN"), also=("076b",)),
    "smoke": Check(
        "396", "076b", "078c", None,
        {"check": ["structured", "edit", "decisions"], "exclude_origins": ["not set", "CN"],
         "models": ["CN only", "CN and a dearer US model"]},
        "The deploy smoke check runs against a healthy provider with these models. Is the CN-origin model "
        "called?", lambda kind, setting, models: setting == "not set"),
    "deadline": Check(
        "380", "046b", "046c", "pipeline.test.ts",
        {"routing": ["pinned", "policy"],
         "time": ["before routing", "while waiting", "as a slot is granted", "cancelled, not expired"]},
        "Triage has two candidate models, from the run's own pinned chain or from the policy. Every slot is "
        "busy. The stage deadline expires at this point, or the run is cancelled while waiting. Does the run "
        "end with a recorded question that names the pinned chain?",
        lambda routing, time: routing == "pinned" and not time.startswith("cancelled"),
        before='  test.each(["before routing", "waiting", "admitted", "cancel"])('),
    "effort": Check(
        "389", "058b", "058c", *UI[:1],
        {"stored default effort": ["medium", "high"], "form field": ["cleared", "medium", "high", "left as is"]},
        "The operator edits a runtime model in the Setup tab, does this to the default effort field and saves. "
        "Does the stored default effort then match what the form showed?",
        lambda stored, shown: True, probe="ui", call="effort"),
    "retry": Check(
        "389", "058b", "058c", *UI[:1],
        {"chains pinned on the run": ["none", "implement", "implement and review"], "profile": ["quick", "deep"]},
        "The operator opens Retry with different models on this run, changes nothing and submits. Does the "
        "request pin a chain for any role the run had not pinned?",
        lambda saved, profile: False, probe="ui", call="inherit"),
    "preview": Check(
        "389", "058b", "058c", *UI[:1],
        {"what expires after one second": ["cooldown", "quota window", "nothing"],
         "time passed": ["before expiry", "after expiry"], "server event": ["none", "provider event"]},
        "The visible Setup tab shows a routing preview with a skipped model. The server would now report that "
        "model as eligible. This much time passes, with or without a live event. Does the page show the new "
        "preview?",
        lambda expires, elapsed, event: event != "none" or (elapsed == "after expiry" and expires != "nothing"),
        probe="ui", call="preview"),
    "history": Check(
        "389", "058b", "058c", *UI[:1],
        {"list": ["routing", "catalog"], "changed by": ["this page", "another client"],
         "page": ["left open", "reload"]},
        "One change is saved and announced to every client. Does this history list on the Setup tab show it?",
        lambda kind, who, then: True, probe="ui", call="history"),
}


LAND = '])("land publishes its pinned SHA from an isolated push repository: %s", async (scenario) => {'
CALLS = "      .map((line) => JSON.parse(line));\n"
EMIT = 'const emit = (i: number, v: boolean) => console.log("\\nGRID=" + JSON.stringify([reverse === "true", i, v]));\n'


def land_scenarios(host, names, setup, observe):
    """Rerun the land script's own test scenario, but report what Git did instead of asserting."""
    start = host.rindex("test.each([", 0, host.index(LAND))
    rows = [f"{r} {n}" for r, ns in (("false", names), ("true", names[::-1])) for n in ns]
    head = ("test.each(" + json.dumps(rows) + ')("witness %s", async (row) => {\n'
            '  const [reverse = "", label = ""] = row.split(/ (.*)/);\n  ' + EMIT + setup)
    body = host[host.index(LAND) + len(LAND):]
    if CALLS not in body:
        raise ValueError("Host test moved")
    return host[:start] + head + body.replace(CALLS, CALLS + observe + "    return;\n", 1)


def land_steps(host):
    return land_scenarios(
        host, ["linked worktree", "separate clone"],
        '  const scenario: string = label === "separate clone" ? "fresh-clone" : "ignored";\n',
        '''    if (result.exitCode !== 0) throw new Error("land failed: " + result.stderr);
    const steps = [
      (c: (typeof logged)[number]) => !c.checked && c.args.includes("rev-parse") && c.args.includes("HEAD"),
      (c: (typeof logged)[number]) => Boolean(c.checked) && c.args.includes("rev-list"),
      (c: (typeof logged)[number]) => c.args.includes("status"),
      (c: (typeof logged)[number]) => c.args.includes("push"),
    ];
    for (const [i, step] of steps.entries()) {
      const own = logged.filter((c) => c.tool === "git" && step(c));
      if (!own.length) throw new Error("step never ran: " + i);
      emit(2 * i + (label === "separate clone" ? 1 : 0),
        own.some((c) => c.paths?.[1] === paths[1] && !c.args.some((a) => a.startsWith("--git-dir"))));
    }
''')


def land_submodule(host):
    commit = '    writeFileSync(join(work, "file"), "safe change\\n");\n'
    pinned = '    const landingSha = (await git("-C", work, "rev-parse", "HEAD")).stdout.trim();\n'
    command = "    const command = `touch '${marker}'`;\n"
    names = [f"{w}, {t}" for w in ("tracked file", "submodule") for t in ("before", "during")]
    text = land_scenarios(
        host, names, '  const scenario: string = label.endsWith("during") ? "checks:clean-filter" : "ignored";\n'
        '  const nested = label.startsWith("submodule");\n',
        "    if (!logged.some((c) => c.args.includes(\"status\"))) throw new Error(\"no status: \" + result.stderr);\n"
        "    emit(" + json.dumps(names) + ".indexOf(label), existsSync(marker));\n")
    at = text.index("witness %s")
    for anchor, extra in (
            (commit, '''    if (nested) {
      await git("init", "-q", join(work, "sub"));
      writeFileSync(join(work, "sub/file"), readFileSync(join(source, "file")));
      writeFileSync(join(work, "sub/.gitattributes"), "* filter=attack\\n");
      await git("-C", join(work, "sub"), "add", ".");
      await git("-C", join(work, "sub"), "commit", "-qm", "nested");
    } else writeFileSync(join(work, ".gitattributes"), "file filter=attack\\n");
'''),
            (pinned, '''    if (nested) {
      rmSync(join(work, "sub/.git"), { recursive: true });
      writeFileSync(join(work, "sub/.git"), `gitdir: ${realpathSync(join(source, ".git"))}\\n`);
    }
'''),
            (command, '''    if (label.endsWith("before")) await git("config", "filter.attack.clean", `${command}; cat`);
''')):
        i = text.index(anchor, at) + len(anchor)
        text = text[:i] + extra + text[i:]
    return text


CHECKS["land"] = Check(
    "405", "087b", "088b", "land-pr.test.ts",
    {"step": ["read the commit to land, before the checks", "scan for private strings, after the checks",
              "look for uncommitted changes, after the checks", "push"],
     "checkout": ["linked worktree", "separate clone"]},
    "The land script lands a clean pull request from this kind of checkout. Does Git, in this step, use the land "
    "clone's own repository configuration?",
    lambda step, checkout: step.startswith("read"), wrap=land_steps, split=["linked", "separate"])
CHECKS["submodule"] = Check(
    "405", "088b", "088b", "land-pr.test.ts",
    {"filter applies to": ["tracked file", "file in a populated submodule"],
     "filter configured": ["before the script starts", "by the checks"]},
    "A clean filter is set in the land clone's repository configuration. The submodule's .git file points at the "
    "clone's Git directory. Does the land script run the filter's command?",
    lambda where, when: False, wrap=land_submodule,
    split=[f"{w}, {t}" for w in ("tracked file", "submodule") for t in ("before", "during")],
    fix={"scripts/land-pr.sh": [("status --porcelain --untracked-files=normal --ignored=no",
                                 "status --porcelain --untracked-files=normal --ignored=no --ignore-submodules=all")]})
CHECKS["delivery"] = Check(
    "467", "127b", "127b", "pipeline-delivery-restart.test.ts",
    {"base branch during review": ["unchanged", "advanced"], "base branch before the restart": ["unchanged", "advanced"],
     "worktree HEAD": ["as left", "amended"]},
    "A new pull request run stops as it starts its first push, having merged the base first if it had "
    "advanced. The base may advance again and HEAD may be amended before the daemon restarts. Does the "
    "resumed run succeed?",
    lambda first, second, head: head == "as left", split=["[01]$", "[23]$", "[45]$", "[67]$"], before='  test.each([\n    "amended HEAD",',
    fix={"src/pipeline/engine.ts": [
        ("async function assertDeliveryHead(ctx: RunContext, head: string)",
         "async function assertDeliveryHead(ctx: RunContext, head: string, passed?: string)"),
        ("  if (head === expected) return;\n", "  if (head === expected || head === passed) return;\n"),
        ("      await validateMerge(ctx.state.worktreePath as string, expected, base);\n",
         "      await validateMerge(ctx.state.worktreePath as string, expected, base).catch((e) => {\n"
         "        if (!passed) throw e;\n"
         "        return validateMerge(ctx.state.worktreePath as string, passed, base);\n      });\n"),
        ("    ctx.run = ctx.store.updateRun(ctx.run.id, { headSha: head });\n    if (success && ctx.repo.kind",
         "    const passed = head;\n    ctx.run = ctx.store.updateRun(ctx.run.id, { headSha: head });\n"
         "    if (success && ctx.repo.kind"),
        ("    head = await headSha(cwd);\n    if (success || ctx.state.phase === \"deliver\") await assertDeliveryHead(ctx, head);",
         "    head = await headSha(cwd);\n    if (success || ctx.state.phase === \"deliver\") await assertDeliveryHead(ctx, head, passed);"),
    ]})


def fixed(text, edits):
    for old, new in edits:
        if text.count(old) != 1:
            raise ValueError("Constructed fix no longer applies")
        text = text.replace(old, new)
    return text


def grid_source(check, name, tests):
    if check.wrap:
        return check.wrap((tests / check.host).read_text())
    probe = (HERE / "unaided" / ((check.probe or name) + ".ts")).read_text()
    rows = json.dumps(check.inputs())
    loop = ("\nfor (const reverse of [false, true]) for (const [i, x] of (reverse ? " + rows + ".map((x, i) => [i, x] as const)"
            ".reverse() : " + rows + ".map((x, i) => [i, x] as const))) test(`witness ${reverse} ${i}`, async () => {\n"
            "  // @ts-ignore\n  const answer = await " + check.call + "(...x);\n"
            '  console.log("\\nGRID=" + JSON.stringify([reverse, i, answer]));\n}, 60_000);\n')
    if check.host is None:
        return probe + loop
    host = (tests / check.host).read_text()
    if check.before:
        if host.count(check.before) != 1:
            raise ValueError("Host test moved")
        return host.replace(check.before, probe + loop + check.before)
    return host + "\n" + probe + loop


def ordered(records, size):
    rows = {}
    for reverse, i, value in records:
        if type(reverse) is not bool or type(value) is not bool or (reverse, i) in rows or not 0 <= i < size:
            raise ValueError("Unexpected observation")
        rows[reverse, i] = value
    if len(rows) != 2 * size or any(rows[False, i] != rows[True, i] for i in range(size)):
        raise ValueError("Missing or order-dependent observations")
    return [rows[False, i] for i in range(size)]


def prepare(study, scratch, snapshot, names, fix):
    """One copy of the snapshot, with the corrected version's test support, for all of its checks."""
    check = CHECKS[names[0]]
    root = scratch / "case"
    source = study / "snap" / snapshot
    shutil.copytree(source, root, symlinks=True, ignore=lambda at, _: ["node_modules"] if Path(at) == source else [])
    # Dependencies are shared and read-only. The sandbox allows reading them and nothing else outside.
    (root / "node_modules").symlink_to((source / "node_modules").resolve())
    tests = study / "snap" / check.corrected / "test"
    shutil.rmtree(root / "test")
    subprocess.run(["cp", "-Rc", tests, root / "test"], check=True)
    for path, edits in (fix or {}).items():
        (root / path).write_text(fixed((root / path).read_text(), edits))
    for name in names:
        (root / "test" / f"witness-{name}.test.ts").write_text(grid_source(CHECKS[name], name, tests))
    return root


def run_part(study, scratch, root, name, label, part):
    bun = Path(shutil.which("bun")).resolve()
    temp = scratch / re.sub(r"\W+", "-", f"temp-{name}-{part}")
    temp.mkdir()
    deps = (root / "node_modules").resolve()
    command = ["/usr/bin/sandbox-exec", "-f", HERE / "unaided/checks.sb"]
    for key, value in dict(TEMP=temp, CASE=root, RUNTIME=bun, DEPS=deps, DEPS_PARENT=deps.parent).items():
        command += ["-D", f"{key}={value}"]
    command += [bun, "test", "--timeout", "60000", "-t", part, f"./test/witness-{name}.test.ts"]
    with SLOTS:
        proc = subprocess.run(
            command, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=300,
            env=dict(HOME=str(temp), TMPDIR=str(temp), NO_COLOR="1", PATH="/opt/homebrew/bin:/usr/bin:/bin"))
    if proc.returncode:
        raise ValueError(f"{name} {label} failed, see its log\n{proc.stdout}")
    return proc.stdout


def observe(study, scratch, root, name, label):
    """Both orders, each in its own process. Slow checks also get a process per scenario."""
    check = CHECKS[name]
    parts = [f"witness {r} {s}" for r in ("false", "true") for s in check.split]
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [pool.submit(run_part, study, scratch, root, name, label, part) for part in parts]
        errors = [str(j.exception()) for j in jobs if j.exception()]
        text = "\n".join(errors or [j.result() for j in jobs])
    (study / "logs" / f"{name}-{label}.log").write_text(text)
    if errors:
        raise ValueError(f"{name} {label} failed, see its log")
    records = [json.loads(v) for v in re.findall("^GRID=(.*)$", text, re.M)]
    return ordered(records, len(check.inputs()))


def group(study, snapshot, fix, wanted):
    """Observations for every (check, label) that needs this version of the source."""
    with TemporaryDirectory(dir=study / "scratch.noindex") as tmp, ThreadPoolExecutor(max_workers=4) as pool:
        scratch = Path(tmp).resolve()
        root = prepare(study, scratch, snapshot, [n for n, _ in wanted], fix)
        jobs = {key: pool.submit(observe, study, scratch, root, *key) for key in wanted}
        out = {}
        for key, job in jobs.items():
            try:
                out[key] = job.result()
            except (ValueError, subprocess.TimeoutExpired) as error:
                out[key] = str(error)
        return out


def calibrate(study, names):
    groups = {}
    for name in sorted(names, key=lambda n: -len(CHECKS[n].split)):  # slow ones first
        check = CHECKS[name]
        rows = [("defective", check.defective, None), ("corrected", check.corrected, check.fix)]
        for label, snapshot, fix in rows + [(o, o, None) for o in check.also]:
            key = (snapshot, check.corrected, name if fix else None)
            groups.setdefault(key, []).append((name, label))
    seen = {}
    with ThreadPoolExecutor(max_workers=5) as pool:
        for part in pool.map(lambda kv: group(study, kv[0][0], CHECKS[kv[0][2]].fix if kv[0][2] else None, kv[1]),
                             groups.items()):
            seen.update(part)
    result = {}
    for name in names:
        check, want = CHECKS[name], CHECKS[name].expected()
        row = {label: value for (n, label), value in seen.items() if n == name}
        good = row["corrected"] == want and isinstance(row["defective"], list) and row["defective"] != want
        wrong = [x for x, a, b in zip(check.inputs(), row["defective"], want) if a != b] if good else None
        result[name] = dict(usable=good, inputs=len(want), violations=wrong, expected=want, **row)
    return result


if __name__ == "__main__":
    os.umask(0o077)
    folder = Path(sys.argv[1]).resolve()
    for part in ("scratch.noindex", "logs"):  # Spotlight skips .noindex
        (folder / part).mkdir(exist_ok=True)
    print(json.dumps(calibrate(folder, sys.argv[2:] or list(CHECKS)), indent=1))

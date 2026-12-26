"""Prepare isolated fixtures or explicitly request live, tool-free repair proposals."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

from fix_outcomes import CASES, MODELS, prepare, source_path, verify_jobs


def references(case, original):
    """Small interventions on private snapshots to validate the tests, never sent to a model."""
    if case == "ci":
        anchor = "const red = !!failed;"
        pending = 'const red = !!failed || (!!state.get(name)?.red && group.some(c => c.status !== "completed"));'
        lead = original.replace(anchor, pending)
        full = lead[:lead.index("  for (const name of state.keys())")] + lead[lead.index("  for (const [name, group]"):]
        broken = full.replace(pending, "const red = !!failed || !!state.get(name)?.red;")
    else:
        blocked = '  if (land?.state === "blocked")'
        start = original.index(blocked)
        def action(label):
            pos = original.index('return result("' + label + '",')
            return original[pos:original.index('");', pos)+3]
        lead = original[:start] + (
            '  if (run.status === "resolved") return result("Resolved", "No action needed.");\n'
            '  if (run.status === "cancelled") ' + action("Cancelled") + '\n'
            '  if (pr?.state === "CLOSED") ' + action("PR closed") + '\n'
        ) + original[start:]
        full = lead.replace("Inspect the closed PR and resolve the run if appropriate.", "Inspect the closed PR.")
        broken = full.replace(blocked, "  if (false)")
    if len({original, lead, full, broken}) != 4:
        raise ValueError("Control anchor changed")
    return dict(original=original, lead=lead, full=full, broken=broken)


def fixture(case, folder):
    here = Path(__file__).resolve().parent
    hidden = (here / ("repair_" + case + ".ts")).read_text()
    if case == "ci":
        # Reuse the original fake GitHub client and poller clock, excluding its test cases.
        fixture, marker, _ = (folder / "test/ci-classifier.test.ts").read_text().partition('test("')
        if not marker:
            raise ValueError("Missing original fixture")
        hidden = fixture + hidden
    return hidden


def copy_snapshot(source, folder):
    if (source / "evals").exists() or (source / ".git").exists() or any(p.is_symlink() for p in source.rglob("*")):
        raise ValueError("Expected a stripped dev snapshot")
    shutil.copytree(source, folder)
    subprocess.run(["bun", "install", "--offline", "--frozen-lockfile", "--ignore-scripts"],
                   check=True, cwd=folder)


def setup(root, directory):
    if directory.exists():
        raise ValueError("Choose a new private scratch directory")
    prepare(root, directory)
    for key, (cohort, case, *_) in CASES.items():
        source = root / ("judge-direction-" + cohort) / case / "head"
        folder = directory / key
        copy_snapshot(source, folder)
        (folder / "test/private.test.ts").write_text(fixture(key, folder))
        for kind, src in references(key, (folder / source_path(key)).read_text()).items():
            (directory / (key + "." + kind)).write_text(src)


def generate(root, directory, codex):
    jobs = verify_jobs(root, directory)
    generate_jobs(directory, codex, jobs)


def generate_jobs(directory, codex, jobs):
    if any((directory / "empty").iterdir()):
        raise ValueError("Use an empty working directory")
    commands = {
        "terra": [codex, "exec", "--disable", "shell_tool", "--disable", "unified_exec",
                  "--skip-git-repo-check", "--ephemeral", "--ignore-user-config", "--no-subagents",
                  "-s", "read-only", "-m", MODELS["terra"], "-c", 'model_reasoning_effort="medium"', "-"],
        "sonnet": ["claude", "-p", "--model", MODELS["sonnet"], "--effort", "high", "--output-format",
                   "json", "--tools", "", "--strict-mcp-config", "--safe-mode", "--no-session-persistence",
                   "--permission-mode", "dontAsk"],
    }

    def one(job):
        base = directory / job["job"]
        if base.with_suffix(".out").exists():
            return
        start = time.monotonic()
        with base.with_suffix(".log").open("wb") as log:
            result = subprocess.run(commands[job["model"]], cwd=directory / "empty", check=True,
                                    input=base.with_suffix(".txt").read_bytes(), stdout=subprocess.PIPE,
                                    stderr=log, timeout=320)
        elapsed = round(time.monotonic()-start, 3)
        if job["model"] == "sonnet":
            r = json.loads(result.stdout)
            if r["is_error"] or set(r["modelUsage"]) != {MODELS["sonnet"]} or r["num_turns"] != 1:
                raise ValueError("Unexpected model response")
        elif "model: " + MODELS["terra"] not in base.with_suffix(".log").read_text()[:1000]:
            raise ValueError("Unexpected model")
        base.with_suffix(".seconds").write_text(str(elapsed))
        base.with_suffix(".out").write_bytes(result.stdout)

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(one, jobs))


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--generate", action="store_true", help="Send dev packets to both configured provider CLIs")
    parser.add_argument("--codex", default="/opt/homebrew/bin/codex")
    args = parser.parse_args()
    if args.generate:
        generate(args.root, args.directory, args.codex)
    else:
        setup(args.root, args.directory)

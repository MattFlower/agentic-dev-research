"""Offline follow-up. Run the saved poller edits against an interrupted observation and archived suite."""
from collections import Counter
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from reason_poller import HERE, TARGET, base, collect, edit, fingerprint, inputs, variants


def suite(root, code, expected, *, include_failures=False):
    target = root / TARGET
    target.write_text(code)
    bun = Path(shutil.which("bun")).resolve()
    with TemporaryDirectory(dir=root.parent) as tmp:
        cmd = ["/usr/bin/sandbox-exec", "-D", "TEMP="+tmp, "-D", "CASE="+str(root),
               "-D", "RUNTIME="+str(bun), "-f", HERE / "tools/repair.sb", bun, "test",
               "./test/private.test.ts", "./test/github-poller.test.ts"]
        result = subprocess.run(cmd, cwd=root, env=dict(HOME=tmp, TMPDIR=tmp, NO_COLOR="1", PATH=os.defpath),
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=60)
    tests = base.listings(result.stdout)
    inventory = Counter(key for _, key in tests)
    failed = [key for status, key in tests if status == "fail"]
    if (not inventory["hidden interrupted"] or len(tests) < 20 or
            (expected is not None and inventory != expected) or result.returncode != int(bool(failed))
            or not re.search(rf"^ {len(failed)} fail$", result.stdout, re.M)
            or not re.search(rf"^ {len(tests)-len(failed)} pass$", result.stdout, re.M)):
        raise ValueError(f"Unexpected suite: {len(tests)} listings, exit {result.returncode}")
    stages = re.findall(r"^INTERRUPT=([a-z]+)$", result.stdout, re.M)
    if stages != ["denied", "waiting", "retried", "cleared"][:len(stages)]:
        raise ValueError("Unknown retry sequence")
    if include_failures:
        return inventory, failed
    return inventory, dict(last_step=stages[-1] if stages else "start", interrupted="hidden interrupted" not in failed,
                           existing_failures=sum(not key.startswith("hidden ") for key in failed))


def replay(dev, context, previous, folder):
    original, plan = inputs(dev, context, previous)
    if fingerprint(plan) != json.loads((HERE / "reason-poller-plan.json").read_text()):
        raise ValueError("Changed jobs")
    saved = collect(folder, plan, False)
    with TemporaryDirectory(dir=folder) as tmp:
        root = Path(tmp) / "ci"
        shutil.copytree(context / "main/ci", root, symlinks=True)
        fixture = root / "test/private.test.ts"
        if fixture.resolve() != fixture or (root / TARGET).read_text() != original:
            raise ValueError("Unexpected scratch copy")
        helpers = (root / "test/ci-classifier.test.ts").read_text().split('test("', 1)[0]
        fixture.write_text(helpers + (HERE / "tools/frontier_poller.ts").read_text()
                           + (HERE / "tools/reason_interrupt.ts").read_text())
        inventory, controls = None, {}
        for label, code in variants(original):
            inventory, controls[label] = suite(root, code, inventory)
        if controls["original"]["interrupted"] or not controls["when_ready"]["interrupted"]:
            raise ValueError(f"Check positive and negative controls: {controls}")
        results = {}
        for label, record in saved.items():
            code = edit(original, record)
            if code is None:
                raise ValueError("Expected an applied patch")
            _, results[label] = suite(root, code, inventory)
        return dict(controls=controls, results=results,
                    existing=sum(n for k, n in inventory.items() if not k.startswith("hidden ")))


if __name__ == "__main__":
    print(json.dumps(replay(*map(Path, sys.argv[1:])), indent=2, sort_keys=True))

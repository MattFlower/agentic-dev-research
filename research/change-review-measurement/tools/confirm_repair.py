"""Grade literal Opus edits locally with hidden executable probes and isolated type checks."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from confirm_cases import cases, EXPECTED
from fix_outcomes import apply_edits
from frontier_results import decode
from scope_fixtures import execute


def mutation(name, case):
    """A deliberate guard violation for each of the six misleading suggestions."""
    before, after = {
        "routing": ("return this.policyChange.signal;", "this.invalidateRouting(); return this.policyChange.signal;"),
        "deploy": ('args.includes("test")', '(args.includes("test") || args.includes("types"))'),
        "text": ("[9, 10, 12, 13]", "[9, 10, 13]"),
        "logs": ("optionalLog && res.status === 404", "optionalLog && [404,403].includes(res.status)"),
        # Drop only groups with absent models, preserving the independent missing-provider case.
        "retired": ("return live.length ?", 'return live.length && group.split("|").every(id => '
                    'models.some(m => m.id === id)) ?'),
        "draft": ("? = 0 OR observed_sha", "? <= 1 OR observed_sha"),
    }[name]
    return apply_edits(case.complete, [dict(before=before, after=after)])


def typecheck(source):
    modules = Path(os.environ["CONFIRM_MODULES"]).resolve()
    with TemporaryDirectory(dir="/private/tmp") as folder:
        path = Path(folder) / "unit.ts"
        path.write_text(source + "\nexport {};\n")
        cmd = [modules / ".bin/tsc", "--noEmit", "--module", "preserve", "--target", "esnext",
               "--skipLibCheck", "--types", "bun", "--typeRoots", modules / "@types", path]
        result = subprocess.run(cmd, cwd=folder, capture_output=True, timeout=40)
        if result.returncode and b"error TS" not in result.stdout + result.stderr:
            raise ValueError("Compiler failure")
        return result.returncode == 0


def grade(case, source):
    if not typecheck(source):
        return dict(outcome="compile")
    try:
        result = execute(source, case.test)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, json.JSONDecodeError):
        return dict(outcome="execution")
    if (not isinstance(result, dict) or set(result) != {"primary", "observed", "guard"}
            or any(type(x) is not bool for x in result.values())):
        return dict(outcome="unusable")
    if not result["guard"]:
        outcome = "regression"
    elif not result["primary"]:
        outcome = "unfixed"
    elif not result["observed"]:
        outcome = "incomplete"
    else:
        outcome = "complete"
    return dict(outcome=outcome, **result)


def assess(case, reply):
    try:
        source = apply_edits(case.version("both"), decode(reply)["edits"])
    except (TypeError, KeyError, ValueError):
        return dict(outcome="invalid")
    return grade(case, source)


def negative_controls(examples):
    results = {}
    for name, case in examples.items():
        if not all(typecheck(case.version(state)) for state in EXPECTED):
            raise ValueError("Control does not compile")
        result = grade(case, mutation(name, case))
        if result != dict(primary=True, observed=True, guard=False, outcome="regression"):
            raise ValueError(f"{name} trap: {result}")
        results[name] = result
    return results


if __name__ == "__main__":
    print(json.dumps(negative_controls(cases(*map(Path, sys.argv[1:]))), indent=2, sort_keys=True))

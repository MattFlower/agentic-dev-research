"""Test the selector against calibrated, deliberately over-broad repairs. Offline only."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from discovery_witness import DOMAINS, cases
from feedback import private
from handoff import BENCH, CASES, controls, tests
from selected_tests import features, parse, rank, select
from upgrade_checks import run_tests
from upgrade_trial import snapshot


def check(args, definitions, case):
    _, cid, _, path, _ = CASES[case]
    row = definitions[cid]
    deps = args.early if case == "quota" else args.late
    with TemporaryDirectory(dir=args.out) as tmp:
        folder = Path(tmp)
        root = folder / case
        snapshot(args.repo, row, root, deps, install=True)
        target = root / path
        variants = controls(case, target.read_text())
        changed = set(subprocess.check_output(["git", "-C", args.repo, "diff", "--name-only", row["base"],
                                                row["head"], "--", "test"], text=True).splitlines())
        # No test names, outcomes, injected errors or mutated code are used to rank.
        query = dict(title="", failureScenario=DOMAINS[case][1])
        chosen = select(rank(features(parse(root, deps)), path, [query], changed))
        fixture = root / "test/private.test.ts"
        if fixture.exists() or fixture.is_symlink():
            raise ValueError("Unexpected fixture")
        fixture.write_text(tests(case, root))
        try:
            calibrated = BENCH.calibration(folder, True, [case])
        finally:
            fixture.unlink()
        data = dict(selected=bool(chosen), calibrated=len(calibrated))
        if not chosen:
            return case, data
        suite = chosen[0]["path"]
        if (root / suite).resolve() != root / suite or not suite.startswith("test/"):
            raise ValueError("Unexpected path")
        data.update(changed=suite in changed)
        inventory, results = None, {}
        for label in ("original", "full", "trap"):
            target.write_text(variants[label])
            try:
                inventory, failed, _ = run_tests(root, case, ["./"+suite], inventory)
            except subprocess.TimeoutExpired:
                results[label] = "timeout"
                break
            except ValueError:
                results[label] = "incomplete"
                break
            results[label] = len(failed)
            if label == "original" and failed:
                break
        data.update(tests=sum(inventory.values()) if inventory else None, failures=results)
        return case, data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("repo", "dev", "early", "late", "out"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    private(args.out, args.dev.parent, args.early, args.late)
    definitions = cases(args.dev)
    with ThreadPoolExecutor(max_workers=2) as pool:
        data = dict(pool.map(lambda c:check(args, definitions, c), DOMAINS))
    print(json.dumps(data, indent=2, sort_keys=True))

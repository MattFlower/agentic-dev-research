"""Exercise stage_eval's offline grade path on archived dev runs and damaged copies."""
import argparse
from collections import Counter
from pathlib import Path
import json
import subprocess
import tempfile

from claim_audit import DATA, load


def grade(args, stage, primary, other=None):
    cmd = [args.binary, "--grade-only", "--stage", stage, "--reports",
           DATA / "arms/focused-built/reports", "--cases", args.dev, "--repo", args.repo,
           "--labels", DATA / "labels.json", "--out", primary]
    if other:
        cmd.extend(["--compare", other])
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode not in (0, 1):
        raise RuntimeError(f"stage_eval failed with exit {result.returncode}")
    if result.returncode == 1 and "mismatch" not in (result.stdout + result.stderr).lower():
        raise RuntimeError("grade failed without a mismatch diagnostic")
    return result.returncode


def audit(args):
    if any(c["split"] != "dev" for c in load(args.dev)["cases"]):
        raise ValueError("Only use dev definitions")
    stages = DATA / "stages"
    counts = {}
    for stage in ("check", "reading", "harm"):
        stats = counts[stage] = Counter()
        other = stages / (stage + "-opus-xhigh-1")
        for arm in sorted(stages.glob(stage + "-*")):
            if not arm.is_dir():
                continue
            stats["arms"] += 1
            stats["originalRejected"] += grade(args, stage, arm, other)
            if stage == "harm":
                continue
            for file in sorted((arm / "runs").glob("*.json")):
                saved = load(file)
                if not saved["runs"]:
                    continue
                stats["nonempty"] += 1
                with tempfile.TemporaryDirectory() as root:
                    left = Path(root) / "left"
                    right = Path(root) / "right"
                    for folder in (left, right):
                        (folder / "runs").mkdir(parents=True)
                    (left / "runs" / file.name).write_bytes(file.read_bytes())
                    altered = right / "runs" / file.name
                    altered.write_bytes(file.read_bytes())
                    stats["validPairRejected"] += grade(args, stage, left, right)
                    asked = saved["runs"][0]["asked"]
                    if "F999999" in saved["placed"]:
                        raise ValueError("mutation ID collision")
                    original = asked[0]
                    asked[0] = "F999999"
                    altered.write_text(json.dumps(saved))
                    stats["wrongPrimaryKeyCaught"] += grade(args, stage, right)
                    asked[0] = original
                    saved["mismatches"] = ["deliberate comparison-only inconsistency"]
                    altered.write_text(json.dumps(saved))
                    stats["comparisonOnlyFlagCaught"] += grade(args, stage, left, right)
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "dev", "repo"):
        parser.add_argument(name, type=Path)
    print(json.dumps(audit(parser.parse_args()), indent=2))

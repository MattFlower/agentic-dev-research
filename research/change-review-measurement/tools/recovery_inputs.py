"""Make stage_eval inputs for the recovery screen. Never use these as real reviews."""
import argparse
from pathlib import Path
import json

from claim_audit import DATA, load
from screen import recovery


def prepare(source, destination):
    destination.mkdir(parents=True, exist_ok=False)
    for case in (DATA / "subset.txt").read_text().strip().split(","):
        name = case + ".1.json"
        report = load(source / name)
        candidates = [f for f in report["findings"] if recovery(f)]
        if not candidates:
            continue
        # replay::checked selects by presence of a check, and listed_json
        # supplies only the claim. No prior verdict goes into the prompt.
        marker = next(f["check"] for f in report["findings"] if f.get("check"))
        for finding in candidates:
            finding["check"] = dict(marker, holds="unsure", cause="unclear", intent="none",
                                    quote="", source="", quoteFound=False, why="selection only",
                                    reading="one", passage="", passageSource="", passageFound=False,
                                    otherReading="", harm="unrated", harmWhy="")
        report["findings"] = candidates
        report["notes"] = ["Synthetic selection markers for stage_eval check only. Never count as a review."]
        (destination / name).write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    prepare(args.reports, args.destination)

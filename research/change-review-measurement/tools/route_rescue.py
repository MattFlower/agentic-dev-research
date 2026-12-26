"""Exploratory replay of a second opinion on focused Follow-ups in added files."""
import argparse
import json
from pathlib import Path

from claim_audit import DATA, classify, load
from screen import added


def paths(run):
    answers = set()
    for batch in run["runs"]:
        text = json.loads(batch["printed"])["result"]
        output = json.loads(text[text.index("{"):text.rindex("}") + 1])
        for claim in output["findings"]:
            fid = claim["key"]
            if (fid in batch["asked"] and claim["cause"] == "new_path"
                    and claim["holds"] == "yes" and run["placed"][fid] == "ask"):
                answers.add(fid)
    return answers


def rescue(root, repo, baseline, trial, reports):
    labels = load(DATA / "labels.json")["cases"]
    dev = {c["id"]: c for c in load(root / "dev.json")["cases"] if c.get("split") == "dev"}
    candidates = []
    for path in sorted((root / trial / "runs").glob("*.1.json")):
        case = dev[path.name.split(".")[0]]
        new = added(repo, case)
        report = load(reports / path.name)
        original = load(root / baseline / "runs" / path.name)
        rerun = load(path)
        if [b["asked"] for b in original["runs"]] != [b["asked"] for b in rerun["runs"]]:
            raise ValueError("Batch mismatch")
        asks = paths(rerun)
        for f in report["findings"]:
            fid = f["id"]
            if (original["placed"].get(fid) == "follow_up" and f["file"] in new
                    and f.get("focused")):
                kind, index = classify(labels[case["id"]], f) if baseline != "base-current" else (None, None)
                candidates.append([case["id"], fid, kind, index, fid in asks])
    return candidates


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("repo", type=Path)
    args = parser.parse_args()
    saved = DATA / "models" / "opus-xhigh+codex-6.2"
    runs = [(b, "route-live", saved) for b in ("check-A", "check-B")]
    runs += [("base-repeat", "route-repeat", saved.with_name(saved.name + "-run2")),
             ("base-current", "route-current", args.root / "current")]
    print(json.dumps({b: rescue(args.root, args.repo, b, t, source / "reports")
                      for b, t, source in runs}, indent=2))

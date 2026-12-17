#!/usr/bin/env python3
"""Copy Change Review's measurement results from the eval folder into data/.

Copies, for every arm (whole reviews) and every stage replay: its scorecard
(the printed .txt and summary.json), its saved review reports, and the script
that ran it; and labels.json, every judgement of a shown finding. Leaves out
the scratch Limitless clone, the agents' working folders and raw logs, the
eval binaries, and the cases file (it holds the held-out split).

Refuses to copy a file that names a held-out case, so that nothing here can
contaminate the held-out evaluation. Run it again after new runs: it copies
only what changed.

    python3 -I tools/sync-data.py [~/tempest/change-review-eval]
"""
import json, os, re, shutil, sys
from pathlib import Path

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else "~/tempest/change-review-eval").expanduser()
DST = Path(__file__).resolve().parent.parent / "data"
cases = json.loads((SRC / "cases.backup.json").read_text())
cases = cases["cases"] if isinstance(cases, dict) else cases
HELD_OUT = {c["id"] for c in cases if c.get("split") == "heldout"}
held_out = re.compile(r"\b(" + "|".join(map(re.escape, sorted(HELD_OUT))) + r")\b")

def wanted():
    yield "labels.json"
    yield "subset.txt"
    for group in ("arms", "models", "stages"):
        for path in sorted((SRC / group).iterdir()):
            if path.suffix in (".txt", ".sh"):
                yield path.relative_to(SRC)
            elif path.is_dir():
                for name in ("summary.json", "graded.txt", "graded-by-claim.txt"):
                    if (path / name).is_file():
                        yield (path / name).relative_to(SRC)
                for sub in ("reports", "runs"):
                    for f in sorted((path / sub).rglob("*")) if (path / sub).is_dir() else []:
                        if f.is_file() and f.suffix in (".json", ".txt"):
                            yield f.relative_to(SRC)
    for name in ("summary.json", "graded.txt"):
        yield Path("eval-dev") / name
    for f in sorted((SRC / "eval-dev/reports").glob("*.json")):
        yield f.relative_to(SRC)

copied = skipped = 0
refused = []
for rel in map(Path, wanted()):
    src = SRC / rel
    text = src.read_text(errors="replace")
    if held_out.search(text):
        refused.append(str(rel))
        continue
    # Absolute paths on this machine say nothing useful and name its user.
    text = text.replace(str(Path.home()), "~")
    dst = DST / rel
    if dst.is_file() and dst.read_text(errors="replace") == text:
        skipped += 1
        continue
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(text)
    copied += 1
print(f"copied {copied}, unchanged {skipped}, refused {len(refused)} (name a held-out case)")
for r in refused:
    print("  refused:", r)

"""Preview adjacent related entries from a saved report without changing the source."""
import argparse
import json
from pathlib import Path

from screen import groups


def preview(findings):
    shown = [item for item in findings if item["tier"] in {"fix", "ask"}]
    if len({item["id"] for item in shown}) != len(shown):
        raise ValueError("Non-unique finding identifiers")
    paired = {left["id"]: right for left, right, unique in groups(shown) if unique}
    later = {item["id"] for item in paired.values()}
    for item in shown:
        if item["id"] in later:
            continue
        other = paired.get(item["id"])
        yield {"tier": item["tier"], "entries": [item, other] if other else [item]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    print(json.dumps(list(preview(json.loads(args.report.read_text())["findings"])), indent=2))

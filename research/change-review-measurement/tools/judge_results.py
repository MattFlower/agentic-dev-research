"""Join independent judge answers to local reports without exporting raw code or explanations."""
import argparse
from pathlib import Path
import json
from claim_audit import load


def collect(root, mode):
    folder = root / ("judge-" + mode)
    keys = load(folder / "keys.json")
    rows = {}
    for case, items in keys.items():
        for key, entry in items.items():
            arm, fid, *partner = entry
            item = dict(arm=arm, case=case, ids=entry[1:])
            if mode == "current":
                findings = load(root / "current/reports" / (case + ".1.json"))["findings"]
                item["tier"] = next(f["tier"] for f in findings if f["id"] == fid)
            elif mode == "screen" and not partner:
                name = "recover-repeat" if arm.endswith("run2") else "recover-first"
                tier = load(root / name / "runs" / (case + ".1.json"))["placed"][fid]
                item["tier"] = tier
            rows[(case, key)] = item
    for packet in sorted(folder.glob("review-*.txt")):
        case = packet.name.split(".")[0]
        expected = set(json.loads(packet.read_text().splitlines()[-1])["items"])
        for judge in ["codex", "claude"]:
            answers = load(packet.with_suffix("." + judge + ".json"))["answers"]
            assert sorted(expected) == sorted(a["key"] for a in answers)
            for a in answers:
                item = rows[case, a["key"]]
                assert judge not in item and a.get("why")
                item[judge] = a["verdict"]
                if a.get("recorded") is not None:
                    item[judge + "_index"] = a["recorded"]
    assert all("codex" in row and "claude" in row for row in rows.values())
    return list(rows.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    print(json.dumps({mode: collect(args.root, mode) for mode in ["current", "screen", "gaps"]}, indent=2))

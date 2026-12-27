"""Compare the coverage pass with an ordinary review on new requests. Only `read` contacts a provider.

usage: coverage_report.py read|summary STUDY
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sys

from coverage_trial import call, cases, defects, plan, report
from unaided_trial import READ, READERS, answer, claims, read

SHOWN = ("fix", "ask", "follow_up")
ARMS = ("opus-cover", "opus-general", "codex-cover", "codex-general")


def reviews(study):
    return {n: read(study / "reviews/new" / (r["id"] + ".json"))["findings"] for n, r in cases(study, "new").items()}


def review_reading(study):
    todo = []
    for name, case in cases(study, "new").items():
        known = defects(study, name, case)
        if known:
            keys = {f"D{i}": n for i, n in enumerate(known, 1)}
            body = dict(request=case["prompt"], defects={k: known[n] for k, n in keys.items()},
                        claims=claims(dict(findings=reviews(study)[name])))
            todo += [(study / "coverage/new/read" / f"{name}-review-{m}.json", m, READ + json.dumps(body), keys, name) for m in READERS]
    return todo


def summarize(study):
    table, found, marks = cases(study, "new"), reviews(study), {}
    for path, model, text, keys, name in review_reading(study):
        obj = answer(call(path, model, text)["reply"])
        if set(obj) != set(keys):
            raise ValueError("Unusable reader reply: " + path.name)
        for key, defect in keys.items():
            marks.setdefault((name, defect), []).append(set(obj[key]))
    passes = report(study, "new", study / "coverage/new", plan(study, "new"))
    rows = {}
    for (name, defect), said in marks.items():
        ids = set.intersection(*said)
        tiers = [f["tier"] for f in found[name] if f["id"] in ids]
        row = dict(request=table[name]["source"], snapshot=name, readers_agree=bool(said[0]) == bool(said[1]), review_raised=bool(ids),
                   review_shown=any(t in SHOWN for t in tiers))
        for arm in ARMS:
            m = passes[arm][name]["defects"][defect]
            row[arm] = bool(m.get("findings"))
            row[arm + "-agree"] = m["agree"]
            if "list" in m or arm.endswith("cover"):
                row[arm + "-listed"] = bool(m.get("list"))
        rows[defect] = row
    out = dict(defects=rows, arms={})
    for arm in ARMS:
        new = [d for d, r in rows.items() if r[arm] and not r["review_raised"]]
        hidden = [d for d, r in rows.items() if r[arm] and r["review_raised"] and not r["review_shown"]]
        out["arms"][arm] = dict(
            raised=sum(r[arm] for r in rows.values()), new=len(new), new_requests=len({rows[d]["request"] for d in new}),
            new_by_request=dict(Counter(rows[d]["request"] for d in new)), withheld_before=len(hidden),
            clean_findings=sum(v["findings"] for v in passes[arm].values() if v["kind"] == "clean"),
            real_findings=sum(v["findings"] for v in passes[arm].values() if v["kind"] == "real"),
            median_seconds=sorted(v["seconds"] for v in passes[arm].values())[len(table) // 2],
            usd=round(sum(v["usd"] or 0 for v in passes[arm].values()), 2) or None)
    clean = [f for n, fs in found.items() if table[n]["kind"] == "clean" for f in fs]
    out["review"] = dict(raised=sum(r["review_raised"] for r in rows.values()), shown=sum(r["review_shown"] for r in rows.values()),
                         required=len(rows), requests=len({r["request"] for r in rows.values()}),
                         clean_changes=sum(r["kind"] == "clean" for r in table.values()), clean_findings=len(clean),
                         clean_shown=sum(f["tier"] in SHOWN for f in clean))
    return out


if __name__ == "__main__":
    os.umask(0o077)
    folder = Path(sys.argv[2]).resolve()
    if sys.argv[1] == "read":
        with ThreadPoolExecutor(max_workers=8) as pool:
            got = list(pool.map(lambda j: call(*j[:3]), review_reading(folder)))
        print(json.dumps(dict(done=sum(g is not None for g in got), of=len(got))))
    else:
        print(json.dumps(summarize(folder), indent=1, sort_keys=True))

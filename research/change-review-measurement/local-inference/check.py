"""Recompute headline comparisons from the anonymous local inference export."""
import json
from collections import Counter
from pathlib import Path
from statistics import median


def require(condition, name):
    if not condition:
        raise ValueError(name)


def top_three(row):
    # Within each priority group retain the archived tie order.
    return set(sorted(range(len(row)), key=lambda i: row[i] != "S")[:3])


def check(data):
    truth = data["reference"]
    require(len(truth) == 16 and Counter("".join(truth)) == Counter(S=5, L=42, **{"?": 33}),
            "Wrong reference cohort")
    results = data["deployments"]
    expected = {"Nemo low", "Q6 off", "Q6 low", "Q8 off", "Q8 low"}
    require(set(results) == expected, "Wrong deployments")
    for name, run in results.items():
        harm = run["harm"]
        rows = harm["ratings"]
        require([len(s) for s in rows] == [len(s) for s in truth], name + " report sizes")
        require(set("".join(rows)) <= set("SL-"), name + " rating codes")
        cells = Counter(zip("".join(truth), "".join(rows), strict=True))
        top = sum(t[i] == "S" for t, row in zip(truth, rows) for i in top_three(row))
        times = harm["wall_ms"]
        require(len(times) == 18 and abs(median(times) / 1000 - harm["median_wall_s"]) < .001,
                name + " latency")
        require(abs(sum(times) / 1000 - harm["total_wall_s"]) < .001, name + " total")
        print(name, "ratings", 80 - "".join(rows).count("-"), "serious", cells["S", "S"],
              "top three", top, "false alarms", cells["L", "S"], "of", 42 - cells["L", "-"])
        agree = run["order_agreement"]
        union = agree["shared"] + agree["only_orig"] + agree["only_perm"]
        require(round(agree["shared"] / union, 4) == agree["jaccard"], name + " order agreement")
        for order, extra in (("original", "only_orig"), ("shuffled", "only_perm")):
            pairs = run[order]
            require(pairs["shared"] + pairs["only_recorded"] == 30, name + " recorded links")
            require(pairs["shared"] + pairs["only_local"] == agree["shared"] + agree[extra],
                    name + " link totals")
        require(sum(v.get("calls", 0) for v in run.values()) == (96 if name.endswith("off") else 80),
                name + " call count")
    a, b = (results[n]["harm"] for n in ("Q6 off", "Q8 off"))
    count = sum(x != y for x, y in zip("".join(a["ratings"]), "".join(b["ratings"])))
    changed = sum(top_three(x) != top_three(y) for x, y in zip(a["ratings"], b["ratings"]))
    faster = sum(y < x for x, y in zip(a["wall_ms"], b["wall_ms"]))
    print("Q6 to Q8 off: changed ratings", count, "changed top-three sets", changed,
          "faster batches", faster)
    for arm in ("direct", "codex", "instructions"):
        stages = data["followups"][arm]
        require(len(stages) == 4, arm + " stages")
        for key, cap in (("harm-off-1", 18), ("pairing-unmerged-orig-off", 7),
                         ("pairing-unmerged-perm-off", 7), ("postcheck-off-1", 16)):
            stage = stages[key]
            require(0 <= stage["usable"] <= cap - stage["tool_requests"] <= cap,
                    arm + " stage counts")
        print(arm, "usable", sum(s["usable"] for s in stages.values()),
              "tool requests", sum(s["tool_requests"] for s in stages.values()),
              "seconds", round(sum(s["total_s"] for s in stages.values()), 1))


if __name__ == "__main__":
    check(json.loads(Path(__file__).with_name("results.json").read_text()))

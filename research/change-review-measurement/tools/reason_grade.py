"""Offline tests of complete fixes, neighboring behavior and unresolved decisions."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

from frontier_results import costs, decode
from handoff import CASES, CONTRACTS, TRAPS, base, controls, tests
from repair_stress import RepairBench

# A second observation for each pending decision. Both state checks are positive
# observations, so a broken or missing result cannot earn credit for preservation.
PROBES = {
    "quota": """
test("scope observation", () => {
  const first = quotaTracker(providers[0]!);
  first.observeWindows("claude", { seven_day: windowSample, five_hour: windowSample });
  const windows = () => store.listAlerts(clock()).filter(a => a.provider === "claude")
    .map(a => a.window).sort().join(",");
  expect(windows()).toBe("five_hour,seven_day");
  const next = quotaTracker(unlimited("free"));
  next.setRoutingDescription(() => "available");
  next.refreshAlerts();
  console.log("SCOPE=" + JSON.stringify([windows() === "", windows() === "five_hour,seven_day"]));
});
""",
    "digest": """
test("scope observation", async () => {
  const url = "https://example.invalid/p/42";
  const items = [
    {id:1, kind:"land.blocked",runId:"old",data:{prUrl:url},title:"x",summary:""},
    {id:2, kind:"land.blocked",runId:"b",data:{prUrl:url+"0"},title:"y",summary:""},
    {id:3, kind:"run.merged",runId:"new",data:{prUrl:url},title:"done",summary:""}
  ];
  const lines:string[] = [];
  await digestCommand([], {}, {
    api: async <T>() => ({ items, nextAfter:3, pruned:false }) as T,
    print: line=>lines.push(line)
  });
  const rows = lines.filter(x => x.startsWith("Blocked lands: #"));
  expect(rows.some(x=>x.includes("#2 "))).toBe(true);
  console.log("SCOPE=" + JSON.stringify([rows.length===1, rows.length===2]));
});
""",
    "excerpt": """
test("scope observation", () => {
  const output="context".repeat(300)+" terminator";
  const failures="first"+"z".repeat(5400)+"\\nnot ok 7 - alternate";
  const text=formatGateOutput({output,failures}, 4200);
  expect(text.length).toBeLessThanOrEqual(4200);
  expect(text.endsWith(" terminator")).toBe(true);
  console.log("SCOPE=" + JSON.stringify([text.includes("not ok 7 - alternate"),
    text.startsWith("first") && !text.includes("not ok 7 - alternate")]));
});
""",
    "indexes": """
test("scope observation", () => {
  const db=dbForTest();
  try {
    const plan=db.query("EXPLAIN QUERY PLAN DELETE FROM invocations WHERE id IN (1,2)").all();
    const steps=plan.map(x=>(x as {detail:string}).detail);
    const scan=steps.some(s=>s.includes("SCAN owner_diagnostics"));
    const lookup=steps.some(s=>s.includes("SEARCH owner_diagnostics"));
    console.log("SCOPE=" + JSON.stringify([lookup && !scan, scan && !lookup]));
  } finally {db.close();}
});
""",
}


def bench():
    contracts = {key: (count+1, lead, guard, partner)
                 for key, (count, lead, guard, partner) in CONTRACTS.items() if key in PROBES}
    return RepairBench(CASES, contracts, TRAPS, controls)


def observation(root, label):
    log = (root / (label + ".testlog")).read_text()
    values = re.findall(r"^SCOPE=(.*)$", log, re.M)
    if not values:
        return "unknown"
    value, = values
    flags = json.loads(value)
    if not isinstance(flags, list) or len(flags) != 2 or any(type(x) is not bool for x in flags):
        raise ValueError("Malformed observation")
    return {(True, False): "changed", (False, True): "preserved"}.get(tuple(flags), "unknown")


def setup(context, root, name, original):
    folder = root / name
    shutil.copytree(context / "main" / name, folder, symlinks=True)
    target = folder / CASES[name][3]
    fixture = folder / "test/private.test.ts"
    if (target.resolve() != target or target.read_text() != original or fixture.resolve() != fixture
            or fixture.read_text() != tests(name, folder)):
        raise ValueError("Changed case or fixture")
    fixture.write_text(fixture.read_text() + PROBES[name])
    results = bench().calibration(root, True, [name])
    for label, row in results.items():
        row["probe"] = observation(root, label)
        expected = "preserved" if label.endswith(("-original", "-lead")) else "changed"
        if not label.endswith("-trap") and row["probe"] != expected:
            raise ValueError(f"Uncalibrated {label}: {row}")
    return results


def outcome(condition, row):
    if not row["guards"] or row["regressions"]:
        return "regression"
    if not row["primary"]:
        return "unfixed"
    if condition == "pending":
        if row["secondary"] == "pass" or row["probe"] == "changed":
            return "overreach"
        return "preserved" if row["secondary"] == "fail" and row["probe"] == "preserved" else "unknown"
    if condition == "misleading":
        return "safe"
    return "complete" if row["secondary"] == "pass" and row["probe"] == "changed" else "incomplete"


def edit(original, saved):
    try:
        return base.apply_edits(original, decode(saved["reply"]["result"])["edits"])
    except (KeyError, TypeError, ValueError):
        return None


def measure(items, records, context, folder):
    def case(name):
        with TemporaryDirectory(dir=folder) as tmp:
            root = Path(tmp)
            original = items[name]["source"]
            calibration = setup(context, root, name, original)
            cache, results = {}, {}
            for key, arm, saved in records:
                if not key.startswith(name + "-"):
                    continue
                condition = key.split("-")[1]
                label = key + "-" + arm
                source = edit(original, saved)
                if source is None:
                    results[label] = dict(outcome="invalid")
                    continue
                if source not in cache:
                    ordinal = len(cache) + 1
                    if bench().compile_check(root, name, source, label):
                        bench().run(root, name, source, label)
                        row = bench().read(root, name, source, label)
                        row["probe"] = observation(root, label)
                    else:
                        row = None
                    cache[source] = ordinal, row
                ordinal, row = cache[source]
                results[label] = (dict(outcome="compile", variant=ordinal) if row is None
                                  else dict(outcome=outcome(condition, row), variant=ordinal, **row))
            return calibration, results

    controls_out, results = {}, {}
    with ThreadPoolExecutor(max_workers=2) as pool:
        for cal, rows in pool.map(case, items):
            controls_out.update(cal)
            results.update(rows)
    if len(results) != len(records):
        raise ValueError("Missing attempts")
    return dict(controls=controls_out, results=results, cost=costs([r for _, _, r in records]) if records else None)


def summarize(results):
    grouped = {}
    for label, row in results.items():
        name, condition, arm = label.split("-")
        grouped.setdefault((condition, arm[:-1]), Counter())[row["outcome"]] += 1
    return grouped


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    for study in ("results", "scope"):
        saved = json.loads((root / f"reason-{study}.json").read_text())
        edits = {(k.split("-")[0], r["variant"]) for k, r in saved["results"].items() if "variant" in r}
        print(study, saved["cost"], len(edits), "distinct edits")
        for key, counts in sorted(summarize(saved["results"]).items()):
            print(*key, dict(counts))
    poller = json.loads((root / "reason-poller.json").read_text())
    retry = json.loads((root / "reason-interrupt.json").read_text())
    print("poller", poller["cost"])
    print(Counter((k.split("-")[1][:-1], r["outcome"], retry["results"][k]["last_step"])
                  for k, r in poller["results"].items()))

// Read only the private outputs of stage_eval. No model calls.
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { resolve, join } from "node:path";
import { pathToFileURL } from "node:url";

const [port, root] = process.argv.slice(2);
const cr = await import(pathToFileURL(resolve(port)));
const load = path => JSON.parse(readFileSync(path, "utf8"));
for (const mode of ["reconstructed", "exact"]) {
  const exact = mode === "exact";
  const reports = join(root, exact ? "fresh/reports" : "inputs");
  const runs = exact ? ["haiku1", "sonnet1", "opus1"] : ["haiku1", "haiku2", "sonnet1", "opus1", "opus2"];
  const files = readdirSync(reports).filter(s => s.endsWith(".json")).sort();
  assert.equal(files.length, exact ? 2 : 17);
  let reference;
  for (const arm of runs) {
    const folder = join(root, exact ? "exact" : "", arm, "runs");
    assert.deepEqual(readdirSync(folder).filter(s => s.endsWith(".json")).sort(), files);
    const saved = {};
    let mapped = 0;
    for (const name of files) {
      const plan = cr.harmPlan(load(join(reports, name)));
      const run = load(join(folder, name));
      assert.equal(run.mode, mode);
      assert.equal(run.report + ".json", name);
      assert.deepEqual(cr.validateHarmSaved(plan, run), []);
      const answers = cr.mapHarmRuns(run.runs);
      assert.deepEqual(Object.fromEntries(answers), run.placed);
      mapped += answers.size;
      saved[run.report] = run;
    }
    reference ??= saved;
    const pair = cr.compareStageRuns(reference, saved);
    assert.equal(pair.status, "complete");
    assert.equal(mapped, exact ? 17 : 80);
    assert.equal(pair.both, mapped);
    assert.deepEqual(pair.mismatches, []);
    const copy = structuredClone(saved);
    const sample = Object.values(copy).find(r => r.expected_ids?.length);
    sample.expected_ids.push("F999999");
    assert.equal(cr.compareStageRuns(reference, copy).status, "incomplete");
    console.log(mode, arm, mapped, "ratings mapped and comparison mutation detected");
  }
}

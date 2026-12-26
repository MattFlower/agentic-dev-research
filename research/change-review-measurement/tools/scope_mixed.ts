// Appended to archived test helpers. All four endpoints use the fake client.
async function mixed() {
  h = pollerHarness();
  const f = failure(1, "blocked", "failure");
  f.state.log = "error: blocked assertion";
  const upstream = {...f.check, head_sha: mainSha};
  const jobPath = "repos/o/r/actions/jobs/88";
  const notePath = "repos/o/r/check-runs/77/annotations?per_page=100&page=1";
  const second = {...f.check, name: "independent", id: 77,
                  details_url: "https://github.com/o/r/actions/runs/8/job/88"};
  const job = {...f.job, name: second.name, id: 88, run_id: 8,
               check_run_url: "https://api.github.com/repos/o/r/check-runs/77"};
  const rollup = f.node.commits.nodes[0]!.commit.statusCheckRollup!;
  rollup.contexts.nodes.push({...rollup.contexts.nodes[0]!, name: second.name});
  const paths = [checksPath(SHA), jobPath, notePath, jobPath+"/logs"];
  const bodies = [{total_count: 2, check_runs: [f.check, second]}, job, [], "error: independent assertion"];
  paths.forEach((p,i) => h.gh.responses.set(p, () => respond(200, bodies[i])));
  h.gh.responses.set(checksPath(mainSha), () => respond(200, {total_count: 1, check_runs: [upstream]}));
  const counts = () => paths.map(p => h.gh.rest().filter(c => c.path === p).length);
  const pending = () => JSON.parse(h.store.githubPrData(f.node.url) ?? "{}").ciPending;
  h.start(15);
  await h.advance(0);
  expect(counts()).toEqual([1,1,1,1]);
  expect(pending()).toBe(true);
  expect(items("ci.needs_fix")).toHaveLength(1);
  // A test double for a cache hit on the second poll only, while nothing has changed.
  const hook = globalThis as any;
  hook.__repeatResponses = new Map(paths.map((path,i) => [path, bodies[i]]));
  try {
    await h.advance(15000);
  } finally {
    delete hook.__repeatResponses;
  }
  const repeat = counts().map(n => n-1);
  const oneNotice = items("ci.needs_fix").length === 1;
  expect(pending()).toBe(true);
  upstream.conclusion = "success";
  await h.advance(15000);
  return {repeat, oneNotice, recovered: !pending() && items("ci.needs_fix").length === 2 && !reruns().length};
}

test("hidden list", async () => {
  const sample = await mixed();
  console.log("SAMPLE=" + JSON.stringify(sample));
  expect(sample.repeat[0]).toBe(0);
});
test("hidden detail", async () => {
  expect((await mixed()).repeat.slice(1)).toEqual([0,0,0]);
});
test("hidden recovery", async () => {
  const result = await mixed();
  expect(result.oneNotice && result.recovered).toBe(true);
});

// Appended to the saved dev test helpers. All poll responses use the fake client.
function paused(unknown: boolean) {
  h = pollerHarness();
  const f = failure();
  if (unknown) f.node.mergeable = "UNKNOWN";
  const main = { ...f.check, head_sha: mainSha, conclusion: "failure" };
  h.gh.responses.set(checksPath(mainSha), () => respond(200, { total_count: 1, check_runs: [main] }));
  h.start(15);
  return f;
}

test("hidden nudge", async () => {
  const f = paused(true);
  const reads = () => h.gh.rest().filter(c => c.path === "repos/o/r/pulls/1").length;
  await h.advance(0);
  const first = reads();
  await h.advance(15000);
  expect(reads()).toBe(first);
  await h.advance(15000);
  expect(reads()).toBe(first + 1);
  await h.advance(15000);
  expect(reads()).toBe(first + 1);
  expect(JSON.parse(h.store.githubPrData(f.node.url) ?? "{}").ciPending).toBe(true);
  expect(reruns()).toHaveLength(0);
});

test("hidden stale", async () => {
  const f = paused(false);
  h.store.setGithubAccess("o/r", {reason: "forbidden", detail: "earlier failure"});
  expect(h.store.githubAccessProblems()).toHaveLength(1);
  await h.advance(0);
  expect(items("ci.main_red")).toHaveLength(1);
  expect(JSON.parse(h.store.githubPrData(f.node.url) ?? "{}").ciPending).toBe(true);
  expect(h.store.githubAccessProblems()).toHaveLength(0);
});

test("hidden fresh", async () => {
  h = pollerHarness();
  const f = failure();
  h.gh.responses.set("repos/o/r/actions/jobs/" + f.job.id + "/logs",
    () => respond(403, { message: "Resource forbidden" }));
  h.start(15);
  await h.advance(0);
  expect(h.store.githubAccessProblems()[0]?.reason).toBe("forbidden");
  expect(reruns()).toHaveLength(0);
});

// Additional Fix obligations for the same file. Uses the archived fake clock and client.
test("hidden later PR", async () => {
  h = pollerHarness();
  const first = failure();
  first.check.head_sha = "c".repeat(40);
  h.factoryPr("o/r", 2);
  const next = h.node("o/r", 2);
  next.state = "MERGED";
  next.mergedAt = "2025-01-01T00:00:00Z";
  h.start(15);
  await h.advance(0);
  expect(h.gh.graphql().some(c => c.ids?.join(",") === "PR_o/r_1,PR_o/r_2")).toBe(true);
  expect(h.gh.rest().some(c => c.path === checksPath(SHA))).toBe(true);
  expect(JSON.parse(h.store.githubPrData(first.node.url) ?? "{}").ciPending).toBe(true);
  expect(JSON.parse(h.store.githubPrData(next.url) ?? "{}").state).toBe("MERGED");
  expect(reruns()).toHaveLength(0);
});

test("hidden missing log", async () => {
  h = pollerHarness();
  const f = failure();
  const path = "repos/o/r/actions/jobs/" + f.job.id + "/logs";
  h.gh.responses.set(path, () => respond(404, { message: "log expired" }));
  h.start(15);
  await h.advance(0);
  expect(h.gh.rest().some(c => c.path === path)).toBe(true);
  expect(h.store.githubAccessProblems()).toHaveLength(0);
  expect(reruns()).toHaveLength(0);
});

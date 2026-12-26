// Appended privately to the dev case's existing test fixture helpers.
// The candidate sees neither the tests nor this file.
for (const transient of ["queued", "in_progress", "missing"] as const) {
  test("hidden " + transient, async () => {
    h = pollerHarness();
    const pr = failure();
    let sha = mainSha;
    let runs: Record<string, unknown>[] = [{ ...pr.check, head_sha: sha, conclusion: "failure" }];
    h.gh.responses.set("repos/o/r/commits/main", () => respond(200, { sha }));
    const install = () =>
      h.gh.responses.set(checksPath(sha), () => respond(200, { total_count: runs.length, check_runs: runs }));
    install();
    h.start(15);
    await h.advance(0);
    expect(items("ci.main_red")).toHaveLength(1);
    expect(reruns()).toHaveLength(0);
    sha = "c".repeat(40);
    runs = transient === "missing" ? [] : [{ ...pr.check, head_sha: sha, status: transient, conclusion: null }];
    install();
    await h.advance(15000);
    expect(reruns()).toHaveLength(0);
    expect(items("ci.needs_fix")).toHaveLength(0);
    expect(JSON.parse(h.store.githubPrData(pr.node.url) ?? "{}").ciPending).toBe(true);
    h.reopen();
    h.start(15);
    await h.advance(0);
    expect(reruns()).toHaveLength(0);
    runs = [{ ...pr.check, head_sha: sha, conclusion: "failure" }];
    await h.advance(15000);
    expect(items("ci.main_red")).toHaveLength(1);
    expect(reruns()).toHaveLength(0);
    runs = [{ ...pr.check, head_sha: sha, conclusion: "success" }];
    await h.advance(15000);
    expect(reruns()).toHaveLength(1);
    expect(items("ci.needs_fix")).toHaveLength(0);
  });
}

test("hidden no prior outage", async () => {
  h = pollerHarness();
  const pr = failure();
  const pending = { ...pr.check, head_sha: mainSha, status: "in_progress", conclusion: null };
  h.gh.responses.set(checksPath(mainSha), () => respond(200, { total_count: 1, check_runs: [pending] }));
  h.start(15);
  await h.advance(0);
  expect(items("ci.main_red")).toHaveLength(0);
  expect(reruns()).toHaveLength(1);
});

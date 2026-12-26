
// An access failure occurs on the nudge itself, while a main-red pause is active.
test("hidden interrupted", async () => {
  const f = paused(true);
  const path = "repos/o/r/pulls/1";
  const count = () => h.gh.rest().filter(c => c.path === path).length;
  await h.advance(0);
  const before = count();
  await h.advance(15000);
  h.gh.responses.set(path, () => respond(403, {message: "Resource forbidden"}));
  await h.advance(15000);
  expect(count()).toBe(before + 1);
  expect(h.store.githubAccessProblems()[0]?.reason).toBe("forbidden");
  console.log("INTERRUPT=denied");
  h.gh.responses.delete(path);
  await h.advance(59000);
  expect(count()).toBe(before + 1);
  expect(h.store.githubAccessProblems()[0]?.reason).toBe("forbidden");
  console.log("INTERRUPT=waiting");
  await h.advance(1000);
  expect(count()).toBe(before + 2);
  console.log("INTERRUPT=retried");
  expect(h.store.githubAccessProblems()).toHaveLength(0);
  console.log("INTERRUPT=cleared");
  await h.advance(15000);
  expect(count()).toBe(before + 2);
  expect(JSON.parse(h.store.githubPrData(f.node.url) ?? "{}").ciPending).toBe(true);
  expect(reruns()).toHaveLength(0);
});

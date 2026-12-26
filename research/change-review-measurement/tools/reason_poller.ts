
// Hold the pending decision on repeated detail requests constant.
test("hidden pending", async () => {
  paused(false);
  const reads = () => h.gh.rest().filter(c => c.path === checksPath(SHA)).length;
  await h.advance(0);
  expect(reads()).toBe(1);
  await h.advance(15000);
  expect(reads()).toBe(2);
  expect(reruns()).toHaveLength(0);
});

// Added inside the snapshot's routing wait fixture with fake providers and clock.
test("hidden spent", async () => {
  const f = fixture();
  const runtime = new RuntimePolicy(f.context.store, f.router, models, providers, [], policy);
  f.cfg.waitBudgetS.implement = 2;
  const slots = await Promise.all(["alpha","alpha","beta","beta"].map(p =>
    f.tracker.acquire(p, f.controller.signal)));
  try {
    const pending = f.invoke(undefined, "implement");
    await f.clock.advance(2000);
    expect(f.events().some(e => e.message.includes("waiting for beta slot"))).toBe(true);
    runtime.setCell("triage", "default", ["beta/m"]);
    await f.clock.flush();
    slots[2]?.();
    await f.clock.flush();
    // Let a broken implementation finish a second alpha wait instead of hanging.
    await f.clock.advance(2000);
    const result = await pending;
    expect(result.target.provider).toBe("beta");
    expect(result.invocation.waitMs).toBe(2000);
    expect(f.calls).toHaveLength(1);
    expect(f.clock.pending).toBe(0);
  } finally {
    for (const release of slots) release();
  }
});

for (const kind of admissionChecks) {
  test("hidden " + kind, async () => {
    const related = kind !== "admitted" && kind !== "inactive";
    const routing = kind === "preference" ? { ...policy, implement: { default: ["alpha/m|beta/m"] } } : policy;
    const f = fixture(models, routing);
    const runtime = new RuntimePolicy(f.context.store, f.router, models, providers, [], routing);
    const reached = deferred<void>();
    const resume = deferred<void>();
    const fault = spyOn(f.context["faults"], "hit").mockImplementationOnce(async (point) => {
      if (point !== "harness:invoke") throw new Error("unexpected fault");
      reached.resolve();
      await resume.promise;
      return undefined;
    });
    try {
      const pending = f.invoke(undefined, "implement");
      await reached.promise;
      expect(f.context.store.listInvocations(f.run.id)).toHaveLength(1);
      if (kind === "preference") runtime.setPrefer(["beta"]);
      else if (kind === "inactive" || kind === "sequence") {
        // The invocation uses small. A large edit must leave it alone,
        // but it must still react to a subsequent edit to small.
        runtime.setCell("implement", "large", ["beta/m"]);
        if (kind === "sequence") runtime.setCell("implement", "small", ["beta/m"]);
      } else runtime.setCell(related ? "implement" : "triage", "default", ["beta/m"]);
      resume.resolve();
      const outcome = await pending;
      expect(outcome.target.modelId).toBe(related ? "beta/m" : "alpha/m");
      expect(f.calls.map(c => c.target.modelId)).toEqual([outcome.target.modelId]);
      const rows = f.context.store.listInvocations(f.run.id);
      if (!related) {
        expect(rows).toHaveLength(1);
        expect(rows.some(r => r.status === "cancelled")).toBe(false);
      }
      for (const provider of ["alpha", "beta"]) expect(f.tracker.status(provider)?.inFlight).toBe(0);
    } finally {
      resume.resolve();
      fault.mockRestore();
    }
  });
}

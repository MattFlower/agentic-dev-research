const observe = async (routing: string, expiry: string) => {
  const f = fixture(models, policy, undefined, routing === "pinned" ? { triage: ["alpha/m", "beta/m"] } : undefined);
  const now = spyOn(Date, "now").mockImplementation(f.clock.now);
  const slots = await Promise.all(["alpha", "alpha", "beta", "beta"].map((p) => f.tracker.acquire(p, f.controller.signal)));
  const waiting = deferred<void>();
  const unsubscribe = f.context.store.subscribe((m) => {
    if (m.kind === "event" && m.event.runId === f.run.id && m.event.message.startsWith("waiting for")) waiting.resolve();
  });
  const invoke = RunContext.prototype.invoke;
  const invocation = spyOn(RunContext.prototype, "invoke").mockImplementation(async function (this: RunContext, opts) {
    const deadline = f.clock.now() + 60_000;
    if (expiry === "before routing") await f.clock.advance(60_000);
    return invoke.call(this, { ...opts, deadline });
  });
  const acquire = f.tracker.acquire;
  const admission = spyOn(f.tracker, "acquire").mockImplementation((async (id: string, signal: AbortSignal, ms?: number, onWait?: (n: number) => void) => {
    const release = await acquire.call(f.tracker, id, signal, ms as number, onWait);
    if (release && expiry === "as a slot is granted") await f.clock.advance(60_000);
    return release;
  }) as typeof acquire);
  try {
    const pending = executeRun(f.context.deps, f.run.id, f.controller.signal);
    if (expiry !== "before routing") {
      await waiting.promise;
      if (expiry === "cancelled, not expired") f.controller.abort();
      else if (expiry === "as a slot is granted") slots[0]?.();
      else for (let i = 0; i < 3; i++) await f.clock.advance(20_000);
    }
    await pending;
    return f.context.store.listQuestions(f.run.id).some((q) => q.question.includes("pinned chain: alpha/m, beta/m"));
  } finally {
    admission.mockRestore(); invocation.mockRestore(); now.mockRestore(); unsubscribe();
    for (const release of slots) release();
  }
};

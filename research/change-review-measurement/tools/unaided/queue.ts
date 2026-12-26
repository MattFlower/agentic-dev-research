const observe = async (setting: string, origin: string, when: string) => {
  const f = await evalFixture([], [], {} as Policy, setting === "CN" ? ["CN"] : undefined);
  const { factory } = f;
  const model = factory.router.model("candidate-b");
  if (!model) throw new Error("missing candidate");
  factory.catalog.add({ ...model, id: "dynamic", origin: "US", baseOrigin: "US" });
  const edit = () => factory.catalog.patch("provider-b/dynamic", { origin, baseOrigin: origin });
  if (when === "before starting") edit();
  const release = await factory.tracker.acquire("provider-b", new AbortController().signal);
  const waiting = deferred<void>();
  const acquire = factory.tracker.acquire.bind(factory.tracker);
  const spy = spyOn(factory.tracker, "acquire").mockImplementation((id, signal) => { waiting.resolve(); return acquire(id, signal); });
  try {
    let run: { id: string };
    try { run = factory.evals.submit({ role: "triage", models: ["provider-b/dynamic"], caseIds: ["a"], k: 1 }); }
    catch { return false; }
    const done = factory.evals.wait(run.id);
    await Promise.race([waiting.promise, done]);
    if (when === "while queued") edit();
    release();
    await done;
    return f.calls.length > 0;
  } finally { spy.mockRestore(); release(); await f.close(); }
};

const observe = async (setting: string, origin: string, when: string) => {
  f.close();
  f = chatFixture({ excludeOrigins: setting === "CN" ? ["CN"] : undefined });
  const { factory } = f;
  const model = factory.router.model("fake/chat");
  if (!model) throw new Error("missing chat model");
  factory.catalog.add({ ...model, id: "dynamic", origin: "US", baseOrigin: "US" });
  factory.routing.setCell("chat", "default", ["fake/dynamic"]);
  const edit = () => factory.catalog.patch("fake/dynamic", { origin, baseOrigin: origin });
  if (when === "before sending") edit();
  const release = await factory.tracker.acquire("fake", new AbortController().signal);
  const waiting = deferred<void>();
  const acquire = factory.tracker.acquire.bind(factory.tracker);
  const spy = spyOn(factory.tracker, "acquire").mockImplementation((id, signal) => { waiting.resolve(); return acquire(id, signal); });
  try {
    const pending = send();
    await Promise.race([waiting.promise, pending]);
    if (when === "while queued") edit();
    release();
    await pending;
    return f.specs.length > 0;
  } finally { spy.mockRestore(); release(); }
};

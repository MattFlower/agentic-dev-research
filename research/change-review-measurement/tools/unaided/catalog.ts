const observe = async (reference: string, edit: string) => {
  const db = join(dir, "witness.db"), file = join(dir, "policy.json");
  factory.store.close();
  factory = makeFactory(new Store(db));
  const added = await client()("/api/catalog/models", "POST", { ...customModel, provider: "codex", id: "experiment" });
  if (added.status !== 201) throw new Error("model not added");
  if (reference.startsWith("recommended")) {
    writeFileSync(file, JSON.stringify({ triage: { default: ["codex/experiment@high"] } }));
    factory = makeFactory(factory.store);
    if (reference.endsWith("overridden")) factory.routing.setCell("triage", "default", ["codex/sol@high"]);
  }
  if (reference === "operator") factory.routing.setCell("triage", "default", ["codex/experiment@high"]);
  const [method, body] = { "remove high effort": ["PATCH", { efforts: ["none"] }], "rename backend": ["PATCH", { model: "other-build" }], delete: ["DELETE", undefined] }[edit] as [string, unknown];
  await client()("/api/catalog/models/codex%2Fexperiment", method, body);
  factory.store.close();
  try {
    factory = makeFactory(new Store(db));
    return true;
  } catch {
    writeFileSync(file, "{}");
    factory = makeFactory(new Store(":memory:"));
    return false;
  }
};

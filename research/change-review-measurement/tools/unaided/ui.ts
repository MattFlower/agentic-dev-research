import { Factory as UiFactory } from "../src/app.ts";
import { loadConfig as uiConfig } from "../src/config.ts";
import { fakeHarness as uiHarness } from "../src/harness/fake.ts";
import { customModel as uiModel } from "./provider-config-support.ts";
const effort = async (stored: string, shown: string) => {
  const home = mkdtempSync(join(tmpdir(), "witness-ui-"));
  const h = uiHarness(() => ({ text: "ok" }));
  const factory = new UiFactory(uiConfig({ home, configDir: home, port: 7400 }), { store: new Store(":memory:"), harnesses: { claude: h, codex: h, llm: h } });
  let result = false;
  try {
    factory.catalog.add({ ...uiModel, provider: "codex", id: "experiment", efforts: ["medium", "high"], effort: stored });
    const existing = factory.store.runtimeModels()[0];
    if (existing?.effort !== stored) throw new Error("wrong starting effort");
    await fixture(async (sent) => {
      form.mount({ provider: existing.provider, backend: existing.model, existing: { ...existing, source: "runtime" }, onSaved: () => {}, onCancel: () => {} });
      if (shown !== "left as is") await form.invoke(form.render(), "label", "Default effort", "input", shown === "cleared" ? "" : shown);
      await form.invoke(form.render(), "form", `Edit ${existing.id}`, "submit");
      const body = sent.find((s) => s.method === "PATCH")?.value;
      if (!body) throw new Error("nothing saved");
      factory.catalog.patch(existing.id, body);
      const wanted = shown === "cleared" ? undefined : shown === "left as is" ? stored : shown;
      result = factory.store.runtimeModels()[0]?.effort === wanted;
    });
  } finally { factory.store.close(); rmSync(home, { recursive: true, force: true }); }
  return result;
};
const inherit = async (saved: string, profile: string) => {
  const store = new Store(":memory:");
  const repo = store.upsertRepo({ slug: "retry/local", kind: "local", localPath: dir, url: null, defaultBranch: "main", mergePolicy: "none" });
  const run = { ...store.createRun(repo, { repo: repo.slug, prompt: "Retry", profile: profile as "deep" }), complexity: "small" as const };
  const pinned: RunModels = saved === "none" ? {} : saved === "implement" ? { implement: [first.id] } : { implement: [first.id], review: [second.id] };
  let extra = false;
  try {
    await fixture(async (sent, state) => {
      state.routing.effective.review = { default: { groups: [first.id], layer: "code" }, large: { groups: [second.id], layer: "evals" } };
      retry.mount({ run: { ...run, models: pinned }, onRetried: () => {}, onCancel: () => {} });
      await settle();
      await retry.invoke(retry.render(), "button", "Retry with selected models");
      const post = sent.filter((s) => s.method === "POST").at(-1);
      if (!post) throw new Error("no retry sent");
      extra = Object.keys((post.value?.models as object | undefined) ?? {}).some((role) => !(role in pinned));
    });
  } finally { store.close(); }
  return extra;
};
const preview = async (expires: string, elapsed: string, event: string) => {
  const clock = waitClock();
  const timeout = globalThis.setTimeout, clear = globalThis.clearTimeout, previousDocument = globalThis.document;
  globalThis.document = Object.assign(new EventTarget(), { visibilityState: "visible" }) as unknown as Document;
  const date = spyOn(Date, "now").mockImplementation(clock.now);
  globalThis.setTimeout = ((fn: () => void, ms?: number) => ms === undefined ? timeout(fn) : clock.timer.set(fn, ms)) as unknown as typeof setTimeout;
  globalThis.clearTimeout = ((id: ReturnType<typeof setTimeout>) => typeof id === "number" ? clock.timer.clear(id) : clear(id)) as typeof clearTimeout;
  let shown = false;
  try {
    await fixture(async (_sent, state) => {
      const start = clock.now();
      state.providers = [{ ...provider, windows: expires === "quota window" ? { weekly: { utilization: 1, resetsAt: start + 1000, observedAt: start } } : {} }];
      state.previews = [
        { modelId: "waiting/model", eligible: false, reason: expires === "cooldown" ? `exhausted until ${new Date(start + 1000).toISOString()}` : "over reserve" },
        { modelId: "fallback/model", eligible: true, reason: null },
      ];
      ui.mount();
      await settle();
      state.previews = [{ modelId: "waiting/model", eligible: true, reason: null }];
      await clock.advance(elapsed === "before expiry" ? 500 : 1500);
      if (event === "provider event") ui.emit({ kind: "reconnected" });
      await settle();
      shown = ui.render().includes("<span>waiting/model</span>");
    });
  } finally {
    date.mockRestore(); globalThis.setTimeout = timeout; globalThis.clearTimeout = clear;
    if (previousDocument) globalThis.document = previousDocument; else Reflect.deleteProperty(globalThis, "document");
  }
  return shown;
};
const history = async (list: string, who: string, then: string) => {
  let shown = false;
  await fixture(async (_sent, state) => {
    if (list === "routing") {
      state.routing.history.unshift({ ...(state.routing.history[0] as RoutingSnapshot["history"][number]), id: 9, note: "witness-entry" });
      ui.emit({ kind: "routing", change: state.routing.history[0] as RoutingSnapshot["history"][number] });
    } else if (who === "another client") {
      state.catalog.history.unshift({ id: 9, modelId: "local/witness-entry", oldValue: null, newValue: { ...first, source: "runtime" }, note: "witness-entry", at: 4000 });
      ui.emit({ kind: "catalog" });
    } else {
      await ui.invoke(ui.render(), "button", ">Add<");
      const add = () => ui.render().match(/<form[^>]*aria-label="Add Exact Backend \/ v1"[\s\S]*?<\/form>/)?.[0] ?? "";
      for (const [label, value, event] of [["Unique short id", "session-model", "input"], [">origin", "CN", "input"], [">vendor", "qwen", "change"], [">tier", "2", "change"], ["Note (optional)", "witness-entry", "input"]])
        await ui.invoke(add(), "label", label ?? "", event, value);
      await ui.invoke(add(), "form", "Add Exact Backend", "submit");
    }
    await settle();
    if (then === "reload") { ui.dispose(); ui.mount(); await settle(); }
    const [, routingPart = "", catalogPart = ""] = ui.render().split(/<h2>(?:Routing|Catalog(?: session)?) history/);
    shown = (list === "routing" ? routingPart : catalogPart).includes("witness-entry");
  });
  return shown;
};

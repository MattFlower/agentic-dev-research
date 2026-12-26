import { expect, test } from "bun:test";
import { Store } from "../src/db/store.ts";
import { DEFAULT_POLICY, MODELS, PROVIDERS } from "../src/router/catalog.ts";
import { Router } from "../src/router/router.ts";
import { RuntimePolicy } from "../src/router/runtime-policy.ts";
import { ProviderTracker } from "../src/router/providers.ts";
import { loadConfig } from "../src/config.ts";

for (const mode of ["cell", "prefer", "mixed", "writes"]) {
  test("hidden " + mode, () => {
    const store = new Store(":memory:");
    try {
      const stale = "absent-lab";
      const old = stale + "/retired";
      const live = "codex/luna";
      const save = (key: string, values: string[]) => store.writeRouting(key, values, null, "fixture");
      if (mode === "cell") save("triage.default", [old, live]);
      if (mode === "prefer") save("prefer", [stale, "codex"]);
      if (mode === "mixed") {
        save("triage.default", [old + "|" + live, "claude/opus"]);
        save("prefer", ["codex", stale]);
      }
      const history = store.routingHistory();
      const cells = store.routingCells();
      const preferred = store.routingPrefer();
      const tracker = new ProviderTracker(PROVIDERS, store, loadConfig().reserves, {});
      const router = new Router(tracker);
      const runtime = new RuntimePolicy(store, router, MODELS, PROVIDERS, ["claude"], DEFAULT_POLICY);
      if (mode === "cell" || mode === "mixed") {
        expect(router.getPolicy().triage.default).toEqual(mode === "mixed" ? [live, "claude/opus"] : [live]);
      }
      if (mode === "prefer" || mode === "mixed") expect(runtime.prefer).toEqual(["codex"]);
      if (mode === "writes") {
        expect(() => runtime.setCell("triage", "default", [old, live])).toThrow();
        expect(() => runtime.setPrefer([stale, "codex"])).toThrow();
      }
      expect(store.routingHistory()).toEqual(history);
      expect(store.routingCells()).toEqual(cells);
      expect(store.routingPrefer()).toEqual(preferred);
    } finally {
      store.close();
    }
  });
}

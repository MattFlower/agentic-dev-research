import { expect, test } from "bun:test";
import { writeFileSync } from "node:fs";
import { Factory } from "../src/app.ts";
import { Store } from "../src/db/store.ts";
import { exportProviders, resolveCatalog, runtimeModel } from "../src/router/config-catalog.ts";
import { customModel, providerFixture } from "./provider-config-support.ts";

for (const mode of ["roundtrip", "overridden", "price"]) {
  test("hidden " + mode, async () => {
    const fixture = providerFixture([]);
    const store = new Store(":memory:");
    let app: Factory | undefined;
    try {
      const defaults = resolveCatalog();
      const id = "claude/haiku-5.5";
      const original = defaults.models.find(m => m.id === id)!;
      const saved = runtimeModel({ ...customModel, provider: "claude", id: "haiku-5.5" }, defaults.providers);
      store.writeRuntimeModel(saved.id, saved);
      const history = store.catalogHistory();
      const exported = structuredClone(defaults);
      const entry = exported.models.find(m => m.id === id)!;
      if (mode === "overridden") entry.model = "alternate-backend";
      if (mode === "price") entry.price.input += 1;
      writeFileSync(fixture.file, exportProviders(exported));
      const config = fixture.load();
      const active = config.catalog ?? resolveCatalog(config.raw.providers);
      expect(active.models.find(m => m.id === id)?.source).toBe("config");
      if (mode === "roundtrip") {
        app = new Factory(config, { store });
        const choices = app.models.filter(m => m.id === id);
        expect(choices).toHaveLength(1);
        expect({ ...choices[0], source: undefined }).toEqual({ ...original, source: undefined });
      } else {
        expect(() => new Factory(config, { store })).toThrow("catalog collision");
      }
      expect(store.runtimeModels()).toEqual([saved]);
      expect(store.catalogHistory()).toEqual(history);
    } finally {
      await app?.stop();
      store.close();
      fixture.close();
    }
  });
}

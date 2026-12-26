
// Appended to upgrade_export.ts only during the independent recheck.
for (const mode of ["effort", "cache"]) {
  test("hidden " + mode, () => {
    const fixture = providerFixture([]);
    const store = new Store(":memory:");
    try {
      const exported = structuredClone(resolveCatalog());
      const id = "claude/haiku-5.5";
      const entry = exported.models.find(m => m.id === id)!;
      const saved = runtimeModel({ ...customModel, provider: "claude", id: "haiku-5.5" }, exported.providers);
      store.writeRuntimeModel(saved.id, saved);
      const history = store.catalogHistory();
      if (mode === "effort") entry.effort = "low";
      else entry.price.cacheRead = 0.07;
      writeFileSync(fixture.file, exportProviders(exported));
      const config = fixture.load();
      const actual = (config.catalog ?? resolveCatalog(config.raw.providers)).models.find(m => m.id === id)!;
      expect(actual.source).toBe("config");
      if (mode === "effort") expect(actual.effort).toBe("low");
      else expect(actual.price.cacheRead).toBe(0.07);
      expect(() => new Factory(config, { store })).toThrow("catalog collision");
      expect(store.runtimeModels()).toEqual([saved]);
      expect(store.catalogHistory()).toEqual(history);
    } finally {
      store.close();
      fixture.close();
    }
  });
}

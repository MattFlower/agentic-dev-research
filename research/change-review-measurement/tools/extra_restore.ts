
// Appended to upgrade_restore.ts only during the independent recheck.
for (const mode of ["middle", "retired", "invalid"]) {
  test("hidden " + mode, () => {
    const store = new Store(":memory:");
    try {
      const save = (key: string, values: string[]) => store.writeRouting(key, values, null, "fixture");
      if (mode === "middle") {
        save("triage.small", ["claude/opus|absent-lab/retired|codex/luna"]);
        save("prefer", ["claude", "absent-lab", "codex"]);
      }
      if (mode === "retired") save("prefer", ["codex", "codex/astra"]);
      if (mode === "invalid") save("triage.small", ["codex/luna@bogus", "claude/opus"]);
      const history = store.routingHistory();
      const cells = store.routingCells();
      const prefer = store.routingPrefer();
      const tracker = new ProviderTracker(PROVIDERS, store, loadConfig().reserves, {});
      const router = new Router(tracker);
      const startup = () => new RuntimePolicy(store, router, MODELS, PROVIDERS, [], DEFAULT_POLICY);
      if (mode === "middle") {
        expect(startup().prefer).toEqual(["claude", "codex"]);
        expect(router.getPolicy().triage.small).toEqual(["claude/opus|codex/luna"]);
      } else {
        expect(startup).toThrow();
      }
      expect(store.routingCells()).toEqual(cells);
      expect(store.routingPrefer()).toEqual(prefer);
      expect(store.routingHistory()).toEqual(history);
    } finally {
      store.close();
    }
  });
}

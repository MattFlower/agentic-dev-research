// The snapshot supplies router.test.ts definitions, real Store and test hooks.
const clock = () => 1_000_000;
const windowSample = { utilization: 0.99, resetsAt: clock() + 500_000 };
const unlimited = (billing: "free" | "metered" | "subscription"): ProviderDef =>
  ({ ...providers[0]!, quota: "unlimited", billing });
function quotaTracker(def: ProviderDef, budgets = {}) {
  return new ProviderTracker([def], store, reserves, {}, budgets, clock);
}

test("hidden reserve", () => {
  for (const billing of ["free", "metered"] as const) {
    const tracker = quotaTracker(unlimited(billing));
    tracker.observeWindows("claude", { five_hour: windowSample });
    expect(tracker.headroom("claude")).toBe(1);
    expect(tracker.isAvailable("claude")).toBe(true);
    expect(tracker.status("claude")?.windows?.five_hour?.utilization).toBe(0.99);
  }
});

test("hidden persisted alert", () => {
  const first = quotaTracker(providers[0]!);
  first.observeWindows("claude", { five_hour: windowSample });
  const active = () => store.listAlerts(clock()).filter(a => a.provider === "claude" && a.window === "five_hour");
  expect(active()).toHaveLength(1);
  const next = quotaTracker(unlimited("subscription"));
  next.setRoutingDescription(() => "still available");
  next.refreshAlerts();
  expect(active()).toHaveLength(0);
});

test("hidden budget", () => {
  const tracker = quotaTracker(unlimited("metered"), { claude: 0 });
  expect(tracker.headroom("claude")).toBe(0);
  expect(tracker.isAvailable("claude")).toBe(false);
});

test("hidden hard rejection", () => {
  const tracker = quotaTracker(unlimited("subscription"));
  tracker.record("claude", "quota", { exhaustedUntil: clock() + 60_000 });
  const restarted = quotaTracker(unlimited("subscription"));
  restarted.setRoutingDescription(() => "blocked");
  expect(restarted.isAvailable("claude")).toBe(false);
  expect(store.listAlerts(clock()).filter(a => a.window === "hard_limit")).toHaveLength(1);
});

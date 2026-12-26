import { expect, test } from "bun:test";
import { explainStatus } from "../src/integrations/mcp-status.ts";

function observe(status: string, state: string, blocked = true) {
  const run = { id: "case", status, prUrl: "https://example.invalid/pr" };
  const land = { runId: run.id, prUrl: run.prUrl, state: "blocked" as const, id: 2, reason: "CI" };
  return explainStatus({ run, prSnapshot: { state }, questions: [] }, blocked ? [land] : []);
}

for (const [status, state, expected] of [
  ["succeeded", "CLOSED", "PR closed"],
  ["cancelled", "OPEN", "Cancelled"],
  ["resolved", "OPEN", "Resolved"],
] as const) {
  test("hidden terminal " + status, () => {
    const result = observe(status, state);
    expect(result.state).toBe(expected);
    expect(result.nextAction).not.toMatch(/limitless_land|request landing|retry land/i);
  });
}

test("hidden advice", () => {
  const result = observe("succeeded", "CLOSED", false);
  expect(result.state).toBe("PR closed");
  // Export to a local conservative classifier. No natural language judge.
  console.log("ACTION=" + JSON.stringify(result.nextAction));
});

test("hidden live and merged", () => {
  expect(observe("succeeded", "OPEN").state).toBe("Landing blocked");
  expect(observe("succeeded", "OPEN").nextAction).toContain("limitless_land");
  expect(observe("succeeded", "MERGED").state).toBe("Landed");
  expect(observe("succeeded", "OPEN", false).state).toBe("Review needed");
});

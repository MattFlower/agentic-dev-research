import { expect, test } from "bun:test";
import { digestCommand } from "../src/cli/digest.ts";

async function remaining(kind: string, samePR = true) {
  const prUrl = "https://example.invalid/p/1";
  const url = samePR ? prUrl : "https://example.invalid/p/2";
  const items = [
    { id: 1, kind: "land.blocked", runId: "a", data: { prUrl }, title: "blocked", summary: "" },
    { id: 2, kind, runId: "b", data: kind.startsWith("pr.") ? { url } : { prUrl: url }, title: "event", summary: "" },
  ];
  const lines: string[] = [];
  await digestCommand([], {}, {
    api: async <T>(path: string) => {
      expect(path.startsWith("/api/feed?")).toBe(true);
      return { items, nextAfter: 2, pruned: false } as T;
    },
    print: (s) => lines.push(s),
  });
  const rows = lines.filter(s => s.startsWith("Blocked lands: #"));
  expect(lines[1]).toContain("Blocked lands: " + rows.length);
  return rows.length;
}

test("hidden closed and merged", async () => {
  expect(await remaining("pr.closed")).toBe(0);
  expect(await remaining("pr.merged")).toBe(0);
});
test("hidden run merged", async () => {
  expect(await remaining("run.merged")).toBe(0);
});
test("hidden approval", async () => {
  expect(await remaining("review.approved")).toBe(1);
});
test("hidden distinct PR", async () => {
  expect(await remaining("pr.closed", false)).toBe(1);
  expect(await remaining("land.queued")).toBe(0);
});

import { expect, test } from "bun:test";
import { compareStageRuns } from "../review.mjs";

const row = { report: "case", stage: "check", expectedIds: ["F1"],
  placed: { F1: "fix" }, runs: [{ asked: ["F1"] }] };
function compare(a: object, b: object = a) {
  return compareStageRuns({ case: a }, { case: b });
}
test("hidden same missing", () => {
  expect(compare({ ...row, expectedIds: ["F1", "F2"] }).mismatches.length).toBeGreaterThan(0);
});
test("hidden saved issue", () => {
  const corrupt = { ...row, mismatches: ["unmatched inputs"] };
  expect(compare(corrupt, row).mismatches.length).toBeGreaterThan(0);
  expect(compare(row, corrupt).mismatches.length).toBeGreaterThan(0);
});
test("hidden move", () => {
  const result = compare(row, { ...row, placed: { F1: "ask" } });
  expect(result.mismatches).toEqual([]);
  expect(result.moves).toEqual({ "ask->fix": 1 });
  expect([result.same, result.both]).toEqual([0, 1]);
});
test("hidden valid", () => {
  const clean = compare(row);
  expect(clean.mismatches).toEqual([]);
  expect([clean.same, clean.both]).toEqual([1, 1]);
  expect(compare(row, { ...row, stage: "reading" }).mismatches.length).toBeGreaterThan(0);
});

// The first five tests come from the original failure excerpt suite.
test("hidden capture", () => {
  const output = "a".repeat(7600) + "\n" + "b".repeat(650) + "\nerror: stopped\n(fail) job alpha";
  const got = extractFailures(output);
  expect(got?.length).toBeLessThanOrEqual(8000);
  expect(got).toContain("(fail) job alpha");
  expect(got).toContain("left out");
});

test("hidden presentation", () => {
  const failures = "p".repeat(3900) + "\nerror: stopped\n(fail) job beta";
  const got = formatGateOutput({ failures, output: "end" }, 3000);
  expect(got.length).toBeLessThanOrEqual(3000);
  expect(got).toContain("(fail) job beta");
  expect(got).toContain("left out");
});

test("hidden tail", () => {
  const output = "a".repeat(6200) + "final cleanup error";
  expect(formatGateOutput({ output }, 3000)).toBe(output.slice(-3000));
  const got = formatGateOutput({ output, failures: "x".repeat(5300) + "\n(fail) example" }, 3000);
  expect(got.length).toBeLessThanOrEqual(3000);
  expect(got.endsWith("final cleanup error")).toBe(true);
});

test("hidden short", () => {
  expect(formatGateOutput({ output: "cleanup", failures: "error\n(fail) small" }, 3000))
    .toBe("error\n(fail) small\n\ncleanup");
});

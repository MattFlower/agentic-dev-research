function feedback(prefix: string, diagnostic: string) {
  const output = [prefix, diagnostic, "z".repeat(7000)].join("\n");
  const failures = extractFailures(output);
  const shown = formatGateOutput({ failures, output: output.slice(-6000) }, 3000);
  expect(failures?.length).toBeLessThanOrEqual(8000);
  expect(shown.length).toBeLessThanOrEqual(3000);
  return shown;
}

test("hidden single line", () => {
  const got = feedback("x".repeat(8000), "(fail) checkout total");
  expect(got).toContain("(fail) checkout total");
});

for (const count of [12, 35]) {
  test("hidden diagnostic " + count, () => {
    // Both inputs fit the 39-line history. Only the longer one clips at capture.
    const prefix = Array(count).fill("x".repeat(250)).join("\n");
    const got = feedback(prefix, "error: mismatch\nExpected: 41\nReceived: 42\n(fail) invoice");
    for (const fragment of ["error: mismatch", "Expected: 41", "Received: 42", "(fail) invoice"]) {
      expect(got).toContain(fragment);
    }
  });
}

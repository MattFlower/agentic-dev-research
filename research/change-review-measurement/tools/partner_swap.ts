test("hidden prose", () => {
  expect(extractFailures("not ok retrying")).toBeUndefined();
  const observed = extractFailures("error: context\nok then\nnot ok 2 - actual");
  expect(observed).toContain("error: context");
});

test("hidden todo", () => {
  const expected = Array.from({length: 10}, (_, i) => "not ok " + (i + 1) + " - planned # TODO pending");
  const real = "not ok 11 - actual regression";
  const output = [...expected, real, "z".repeat(7000)].join("\n");
  const shown = formatGateOutput({failures: extractFailures(output), output: output.slice(-6000)}, 3000);
  expect(shown).toContain(real);
});

test("hidden numbered", () => {
  const got = extractFailures("older\nok 1 - success\nerror: diagnostic\nnot ok 2 - failure");
  expect(got).toBe("error: diagnostic\nnot ok 2 - failure");
});

test("hidden recap", () => {
  const got = extractFailures("error: problem\n(fail) example\n1 tests failed:\n(fail) example");
  expect(got?.match(/\(fail\) example/g)?.length).toBe(1);
});

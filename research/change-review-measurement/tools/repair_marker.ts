import { test, expect } from "bun:test";
import { loadOutputPrivacy, privateOutputData } from "../src/util/private-output.ts";
import { registerCredential } from "../src/util/proc.ts";
import { mkdtempSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { tmpdir } from "node:os";

function filter() {
  const old = process.env.LIMITLESS_CONFIG_DIR;
  const dir = mkdtempSync(join(tmpdir(), "policy-"));
  try {
    process.env.LIMITLESS_CONFIG_DIR = dir;
    writeFileSync(join(dir, "private-strings.txt"), "sample-customer.invalid\n");
    const privacy = loadOutputPrivacy();
    if (!privacy) throw new Error("policy unreadable");
    return privacy;
  } finally {
    if (old === undefined) delete process.env.LIMITLESS_CONFIG_DIR;
    else process.env.LIMITLESS_CONFIG_DIR = old;
  }
}

test("hidden plain marker", () => {
  const text = "Summary: output [redacted] at step 1";
  expect(filter()(text)).toBe(text);
});
test("hidden nested marker", () => {
  const data = { "note [redacted]": [{ msg: "[redacted] was printed" }] };
  expect(privateOutputData(data, filter())).toEqual(data);
});
test("hidden mixed field", () => {
  const privacy = filter();
  expect(privacy("[redacted] and sample-customer.invalid")).toBe("[withheld: private text]");
  registerCredential("FAKE_TEST_ONLY", "sample-literal-123");
  expect(privacy("sample-literal-123 [redacted]")).toBe("[withheld: private text]");
});
test("hidden normal field", () => {
  const privacy = filter();
  expect(privacy("Sample-Customer.invalid")).toBe("[withheld: private text]");
  expect(privacy("plain text")).toBe("plain text");
});

import test from "node:test";
import assert from "node:assert/strict";
import { ordered, parts } from "./port_audit.mjs";

test("keep short qualifiers and require a substantial anchor", () => {
  const pieces = parts("“Never ... publish private reports”");
  assert(!ordered(pieces, "publish private reports"));
  assert(!ordered(pieces, "Nevermore publish private reports"));
  assert(ordered(pieces, "Never automatically publish private reports"));
  assert(!ordered(parts("do … not … send"), "do not send"));
  assert(ordered(parts("… publish private reports ..."), "publish private reports"));
});

test("a second occurrence must follow the first without overlap", () => {
  const pieces = parts("publish private reports … reports");
  assert(!ordered(pieces, "publish private reports"));
  assert(ordered(pieces, "publish private reports with other reports"));
  assert(!ordered(parts("Never ... publish private reports"), "publish private reports Never"));
});

test("respect identifier boundaries and normalized comment lines", () => {
  const pieces = parts("not … // publish private\n/// reports");
  for (const prefix of ["nothing", "not_given", "cannot", "𐐀not", "noté"]) {
    assert(!ordered(pieces, prefix + " publish private reports"));
  }
  assert(ordered(pieces, "cannot and must not: publish private reports"));
});

test("a substantial literal can begin immediately after an escaped newline", () => {
  assert(ordered(parts("CONFIG_URL = example"), "intro\\nCONFIG_URL = example"));
});

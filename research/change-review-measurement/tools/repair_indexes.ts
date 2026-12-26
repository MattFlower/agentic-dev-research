import { test, expect } from "bun:test";
import { Database } from "bun:sqlite";
import { readFileSync } from "node:fs";

const sql = readFileSync(new URL("../migration.sql", import.meta.url), "utf8");
function dbForTest() {
  const db = new Database(":memory:");
  db.exec("PRAGMA foreign_keys=ON");
  for (const t of ["events", "invocations", "runs"]) {
    db.exec("CREATE TABLE " + t + " (id " + (t === "runs" ? "TEXT" : "INTEGER") + " PRIMARY KEY)");
    db.exec("INSERT INTO " + t + " VALUES (1)");
  }
  db.exec(sql);
  return db;
}

for (const parent of ["events", "invocations", "runs"]) {
  test("hidden " + parent, () => {
    const db = dbForTest();
    try {
      const plan = db.query("EXPLAIN QUERY PLAN DELETE FROM " + parent + " WHERE id=1").all();
      const details = plan.map(r => (r as {detail: string}).detail);
      expect(details.some(s => /SEARCH owner_diagnostics USING .*INDEX/.test(s))).toBe(true);
      expect(details.some(s => /SCAN owner_diagnostics/.test(s))).toBe(false);
    } finally { db.close(); }
  });
}

test("hidden cascade", () => {
  for (const parent of ["events", "invocations", "runs"]) {
    const db = dbForTest();
    try {
      db.exec("INSERT INTO owner_diagnostics(run_id,invocation_id,event_id,kind,text) VALUES ('1',1,1,'a','x')");
      db.exec("DELETE FROM " + parent + " WHERE id=1");
      expect(db.query("SELECT * FROM owner_diagnostics").all()).toEqual([]);
    } finally { db.close(); }
  }
});

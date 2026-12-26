// Offline probes for the Accelerate port. Run with Node and the path to change-review.mjs.
import { execFileSync } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const cr = await import(pathToFileURL(resolve(process.argv[2])).href);
const dir = mkdtempSync(join(tmpdir(), "citation-check-"));
const write = (name, text) => writeFileSync(join(dir, name), text);
const git = (...args) => execFileSync("git", args, { cwd: dir });
try {
  git("init", "-q");
  git("config", "diff.context", "3");
  const lines = Array.from({ length: 100 }, (_, i) => "policy line " + i);
  write("large", lines.join("\n") + "\n");
  write("policy", "publish private reports\n");
  write("request", "\n".repeat(11) + "publish private reports\n");
  git("add", ".");
  git("-c", "user.name=Probe", "-c", "user.email=probe@example.invalid",
    "-c", "commit.gpgsign=false", "commit", "-qm", "base");
  // Force the diff-only fallback while keeping two separate hunks.
  lines[0] = "x".repeat(2_000_001);
  lines[99] = "last line changed";
  write("large", lines.join("\n") + "\n");
  write("policy", "Never publish private reports\n");
  const scope = cr.collectScope(dir, "HEAD");
  const sources = new cr.Sources(scope);
  const verify = (file, quote) => sources.verifyCitation(file, quote, "a different instruction");
  console.log("1 outside visible rows", verify("large", lines[50]));
  const edges = lines[3] + " " + lines[96];
  console.log("2 across hunks", sources.reviewedMatch("large", edges, 12), verify("large", edges));
  const quote = "Never ... publish private reports";
  console.log("3 edited", verify("policy", quote));
  const check = { holds: "yes", cause: "before", intent: "stated" };
  for (const source of ["request:12", "./request:12"]) {
    const citation = verify(source, "publish private reports");
    console.log("4 unrelated request", source, citation, cr.placed({ ...check, quoteFound: citation.found })[0]);
  }
  write("policy", "publish private reports\n");
  const older = new cr.Sources(cr.collectScope(dir, "HEAD"));
  const absent = older.verifyCitation("policy", quote);
  console.log("3 unchanged", absent, cr.placed({ ...check, quoteFound: absent.found })[0],
    "if missed", cr.placed({ ...check, quoteFound: false })[0]);
} finally {
  rmSync(dir, { recursive: true, force: true });
}

const finding = { id: "F1", file: "policy", tier: "follow_up", reviewers: ["worker"],
  severity: "major", title: "Loss", failureScenario: "Lost", rule: "",
  check: { why: "", harm: "serious", harmWhy: "Same data loss as F&#50;." } };
const page = cr.reportMarkdown({ filesChanged: 1, additions: 1, deletions: 1,
  baseName: "main", base: "01234567", reviewers: [], notes: [], findings: [finding] });
console.log("5", page.split("\n").find(line => line.startsWith("Serious if left")));
const saved = { report: "sample", stage: "check", expectedIds: ["F1"],
  placed: { F1: "fix" }, runs: [{ asked: ["F2"] }] };
console.log("6", cr.validateStagePlaced("check", ["F1"], saved));
const incomplete = { ...saved, expectedIds: ["F1", "F2"], runs: [{ asked: ["F1"] }] };
console.log("7", cr.compareStageRuns({ sample: incomplete }, { sample: incomplete }),
  cr.validateStagePlaced("check", incomplete.expectedIds, incomplete));
const clean = { ...saved, runs: [{ asked: ["F1"] }] };
const flagged = { ...clean, mismatches: ["wrong input"] };
console.log("7 flagged comparison run", cr.compareStageRuns({ sample: clean }, { sample: flagged }));

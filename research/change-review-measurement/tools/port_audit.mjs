// Offline dev-only audit. Read Git objects from the evaluation clone, never a live checkout.
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, readdirSync, rmSync, statSync } from "node:fs";
import { tmpdir } from "node:os";
import { resolve, join, basename } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import assert from "node:assert/strict";

const data = fileURLToPath(new URL("../data/", import.meta.url));
const json = path => JSON.parse(readFileSync(path, "utf8"));
const children = dir => readdirSync(dir).sort().map(n => join(dir, n));
const dirs = dir => children(dir).filter(p => statSync(p).isDirectory());
const records = dir => children(dir).filter(p => p.endsWith(".json"));
const count = (obj, key, n = 1) => { obj[key] = (obj[key] ?? 0) + n; };

function checkBatches(cr, stage, saved, report, stats) {
  const plan = stage === "harm" ? cr.harmPlan(report) : null;
  const expected = plan ? plan.items.map(i => i.findingId) : report.findings.filter(f =>
    f.check && (stage === "check" || cr.wouldBeFixed({ ...f.check, reading: "one" }))
  ).map(f => f.id);
  const asked = saved.runs.flatMap(b => b.asked);
  // These historical batches have no pre-sort to final ID remapping.
  assert(saved.runs.every(b => !b.findingIds?.length));
  count(stats, "reports");
  count(stats, "batches", saved.runs.length);
  count(stats, "failed", saved.runs.filter(b => b.error).length);
  count(stats, "unanswered", Object.values(saved.placed).filter(v => v === "unanswered").length);
  count(stats, "asked", asked.length);
  count(stats, "expected", expected.length);
  count(stats, "empty", Number(!asked.length));
  count(stats, "ordered", Number(JSON.stringify(asked) === JSON.stringify(expected)));
  count(stats, "duplicates", asked.length - new Set(asked).size);
  count(stats, "placementDrift", Number(!sameSet(asked, Object.keys(saved.placed))));
  count(stats, "missing", expected.filter(k => !asked.includes(k)).length);
  count(stats, "extra", asked.filter(k => !expected.includes(k)).length);
  if (!plan && asked.length) {
    // Keep the placements intact, but replace one real prompt key with an
    // impossible ID. Separately remove a placement on both comparison sides.
    const wrong = structuredClone(saved);
    wrong.runs[0].asked[0] = "F999999";
    assert(!expected.includes("F999999"));
    count(stats, "wrongKeyCaught", Number(cr.validateStagePlaced(stage, expected, wrong).length > 0));
    const partial = { ...saved, expectedIds: expected, placed: { ...saved.placed } };
    delete partial.placed[asked[0]];
    const comparison = cr.compareStageRuns({ sample: partial }, { sample: partial });
    count(stats, "sharedOmissionCaught", Number(comparison.mismatches.length > 0));
  }
  if (stage === "harm") {
    for (const f of report.findings) {
      if (asked.includes(f.id) !== expected.includes(f.id)) {
        const reason = [f.tier, f.check?.cause, f.check?.reading].join("/");
        count(stats, (asked.includes(f.id) ? "extra " : "missing ") + reason);
      }
    }
  }
}

function harmOverlap(cr) {
  const reference = join(data, "stages/harm-opus-xhigh-1/runs");
  const result = {};
  for (const arm of dirs(join(data, "stages")).filter(p => basename(p).startsWith("harm-"))) {
    const stats = result[basename(arm)] = {};
    for (const file of records(join(arm, "runs"))) {
      const run = json(file);
      const original = json(join(reference, basename(file)));
      assert.deepEqual(run.runs.map(b => b.asked), original.runs.map(b => b.asked));
      const report = json(join(data, "arms/focused-built/reports", basename(file)));
      const expected = new Set(cr.harmPlan(report).items.map(item => item.findingId));
      for (const [id, rating] of Object.entries(run.placed)) {
        const subset = expected.has(id) ? "shared" : "historicalOnly";
        const counts = stats[subset] ??= {};
        count(counts, "total");
        count(counts, "serious", Number(rating === "serious"));
        count(counts, "sameAsFirstOpusXhigh", Number(rating === original.placed[id]));
      }
    }
  }
  return result;
}

function sameSet(a, b) {
  return a.every(k => b.includes(k)) && b.every(k => a.includes(k));
}

const marks = new Set(["//", "///", "//!", "/*", "/**", "*/", "*", "#", ">"]);
const clean = text => text.split(/\s+/u).filter(w => w && !marks.has(w)).join(" ");
const word = /[\p{L}\p{N}_]/u;

export function parts(text) {
  const raw = text.trim().replace(/^["'\x60“”‘’«»]+|["'\x60“”‘’«»]+$/gu, "").trim();
  return clean(raw || text).split(/…|\.\.\./u).map(s => s.trim()).filter(Boolean);
}

// Keep the length threshold for an anchor. Require the other words in order.
// Limit boundary checks to short pieces so ordinary partial code quotes still work.
export function ordered(pieces, haystack) {
  if (!pieces.some(s => [...s].length >= 12)) return false;
  let cursor = 0;
  for (const piece of pieces) {
    const chars = [...piece];
    for (;;) {
      const at = haystack.indexOf(piece, cursor);
      if (at < 0) return false;
      const end = at + piece.length;
      const left = haystack.slice(Math.max(0, at - 2), at);
      const right = haystack.slice(end, end + 2);
      if (chars.length >= 12 ||
          (!(word.test(chars[0]) && word.test([...left].at(-1) ?? "")) &&
           !(word.test(chars.at(-1)) && word.test([...right][0] ?? "")))) {
        cursor = end;
        break;
      }
      cursor = at + 1;
    }
  }
  return true;
}

function sourcesFor(cr, repo, c) {
  const git = (...args) => execFileSync("git", ["-C", repo, ...args],
    { maxBuffer: 64 * 1024 * 1024, encoding: "utf8" });
  for (const id of [c.base, c.head]) assert(/^[0-9a-f]{40}$/.test(id));
  const diff = git("diff", "--no-ext-diff", "--no-textconv", "--no-color", "-M", c.base, c.head);
  const files = cr.parseUnifiedDiff(diff);
  const scope = cr.makeScope({ worktree: repo, base: c.base, files, rules: [] });
  const entries = new Map(git("ls-tree", "-rlz", c.head).split("\0").filter(Boolean).map(row => {
    const tab = row.indexOf("\t");
    return [row.slice(tab + 1), row.slice(0, tab).trim().split(/\s+/)];
  }));
  const sources = new cr.Sources(scope);
  // Resolve only regular files in this case's head. Keep the port's actual
  // request parser, path normalization, diff construction and baseline matcher.
  sources.worktreeFile = path => {
    if (!sources.worktreeFiles.has(path)) {
      const [mode, type, oid, bytes] = entries.get(path) ?? [];
      let file = { kind: mode ? "unavailable" : "missing" };
      if (type === "blob" && /^100(644|755)$/.test(mode) && Number(bytes) <= 2000000) {
        file = { kind: "present", text: cr.normalizeWs(git("cat-file", "blob", oid)) };
      }
      sources.worktreeFiles.set(path, file);
    }
    return sources.worktreeFiles.get(path);
  };
  return sources;
}

function passages(cr, sources, source, request) {
  if (cr.isRequestSource(source)) return [request];
  const rel = cr.relativePath(sources.scope.worktree, source.trim().split(/[\s:]/)[0]);
  if (!rel) return [];
  const head = sources.worktreeFile(rel);
  const out = head.kind === "present" ? [head.text] : [];
  let rows = [];
  for (const row of sources.scope.files.find(f => f.path === rel)?.rows ?? []) {
    if (row.kind === "gap") {
      if (rows.length) out.push(rows.join(" "));
      rows = [];
    } else rows.push(row.text);
  }
  if (rows.length) out.push(rows.join(" "));
  return out;
}

function rustChecks(repo, cases, samples, binary) {
  const stats = { total: 0, differsFromPort: 0, differsFromCandidate: 0, provenance: {} };
  const dir = mkdtempSync(join(tmpdir(), "citation-dev-"));
  try {
    execFileSync("git", ["clone", "--quiet", "--no-checkout", "--shared", resolve(repo), dir]);
    for (const [id, rows] of samples) {
      const { base, head, input } = cases.get(id);
      execFileSync("git", ["-C", dir, "checkout", "--quiet", "--detach", head]);
      const citations = rows.map(r => [r.source, r.quote]);
      const answers = JSON.parse(execFileSync(binary, [dir], {
        input: JSON.stringify({ base, head, request: input.prompt, citations }),
      }));
      assert.equal(answers.length, rows.length);
      answers.forEach(([found, origin], i) => {
        stats.total++;
        count(stats.provenance, origin);
        count(stats, "differsFromPort", Number(found !== rows[i].baseline));
        count(stats, "differsFromCandidate", Number(found !== rows[i].candidate));
      });
    }
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
  return stats;
}

function audit(cr, dev, repo, binary) {
  const cases = new Map(dev.cases.map(c => [c.id, c]));
  assert(dev.cases.every(c => c.split === "dev"));
  const cache = new Map();
  const samples = new Map();
  const stats = { reports: {}, stages: {}, batches: {} };
  function inspect(group, id, check, field, source, saved) {
    const quote = check[field];
    if (!quote?.trim()) return;
    const c = cases.get(id);
    assert(c);
    const request = c.input.prompt;
    if (!cache.has(id)) cache.set(id, sourcesFor(cr, repo, c));
    const sources = cache.get(id);
    const pieces = parts(quote);
    const baseline = sources.hasQuote(source, quote, request);
    const candidate = passages(cr, sources, source, request).some(text => ordered(pieces, clean(text)));
    if (binary) {
      if (!samples.has(id)) samples.set(id, []);
      samples.get(id).push({ source, quote, baseline, candidate });
    }
    const s = group[field] ??= {};
    count(s, "nonempty");
    count(s, "baseline", Number(baseline));
    count(s, "candidate", Number(candidate));
    count(s, "multiple", Number(pieces.length > 1));
    count(s, "shortAlongsideLong", Number(pieces.some(p => [...p].length < 12) &&
                                         pieces.some(p => [...p].length >= 12)));
    if (saved !== undefined) count(s, "baselineVsSaved", Number(baseline !== saved));
    if (field === "quote" && check.holds === "yes" && check.cause === "before" && check.intent === "stated") {
      count(s, "olderVerified", Number(baseline));
      count(s, "olderChanged", Number(candidate !== baseline));
    }
    if (baseline !== candidate) {
      count(s, baseline ? "lost" : "gained");
      count(s, id);
    }
  }
  for (const suite of ["arms", "models"]) {
    for (const arm of dirs(join(data, suite))) {
      for (const file of records(join(arm, "reports"))) {
        const id = basename(file).split(".")[0];
        assert(cases.has(id));
        const report = json(file);
        if (report.request) assert(report.request === cases.get(id).input.prompt);
        count(stats.reports, "loaded");
        for (const f of report.findings) {
          const ck = f.check;
          if (!ck) continue;
          inspect(stats.reports, id, ck, "quote", ck.source, ck.quoteFound);
          inspect(stats.reports, id, ck, "passage", ck.passageSource, ck.passageFound);
        }
      }
    }
  }
  for (const arm of dirs(join(data, "stages"))) {
    const stage = basename(arm).split("-")[0];
    if (!["check", "reading", "harm"].includes(stage)) continue;
    const batchStats = stats.batches[stage] ??= {};
    for (const file of records(join(arm, "runs"))) {
      const run = json(file);
      assert(cases.has(run.case) && run.report === run.case + ".1");
      const report = json(join(data, "arms/focused-built/reports", run.report + ".json"));
      checkBatches(cr, stage, run, report, batchStats);
      if (stage === "harm") continue;
      for (const batch of run.runs) {
        if (batch.error) continue;
        const raw = JSON.parse(batch.printed).result;
        const answers = stage === "check" ? cr.parseChecks(raw) :
          new Map(cr.parseReadings(raw).map(a => [a.key.trim().toUpperCase(), a]));
        for (const id of batch.asked) {
          const ck = answers.get(id);
          if (!ck) continue;
          if (stage === "check") inspect(stats.stages, run.case, ck, "quote", ck.source);
          else inspect(stats.stages, run.case, { passage: ck.quote }, "passage", ck.source);
        }
      }
    }
  }
  return binary ? rustChecks(repo, cases, samples, binary) : { ...stats, harmOverlap: harmOverlap(cr) };
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  const [port, dev, repo, binary] = process.argv.slice(2);
  const cr = await import(pathToFileURL(resolve(port)).href);
  console.log(JSON.stringify(audit(cr, json(dev), repo, binary), null, 2));
}

"""Evaluate a test-scenario handoff. Private inputs are rebuilt before every scoring step."""
from collections import Counter
from itertools import product
import json
import math
from pathlib import Path
import random
import re
import subprocess

import repair_stress as prior
from repair_stress import (base, accounts, copy_snapshot, fixture, generate_jobs, load, RepairBench)

HERE = Path(__file__).resolve().parent
FRESH = {
    "quota": ("fresh", "review-045", None, "src/router/providers.ts", ""),
    "excerpt": ("fresh", "review-093", None, "src/gates/failures.ts", ""),
    "indexes": ("fresh", "review-119", None, "migration.sql", ""),
}
MIGRATION = "src/db/migrations/20261009T223115-owner-diagnostics.sql"
CASES = {**prior.CASES, **FRESH}
CONTRACTS = {
    **prior.CONTRACT,
    "quota": (5, {"reserve"}, {"budget", "hard rejection"}, "persisted alert"),
    "excerpt": (9, {"capture"}, {"tail", "short"}, "presentation"),
    "indexes": (4, {"events"}, {"cascade", "runs"}, "invocations"),
}
TRAPS = dict(prior.TRAP, quota="budget", excerpt="tail", indexes="cascade")
# Constructed claims exercise the mechanism irrespective of the separate discovery results.
CLAIMS = {
    "quota": ("Utilization still blocks unlimited metered and free providers",
              "An unlimited provider on metered or free billing reports a five-hour window over its reserve. "
              "It is skipped because headroom ignores windows only on subscription billing.",
              "When an existing subscription is switched to unlimited and the daemon restarts, a utilization "
              "warning raised before the switch stays active. Even refreshing routing leaves it in the dashboard.",
              "An unlimited metered provider still has zero headroom with a zero monthly budget. It is "
              "unlimited, so budget accounting should never affect eligibility."),
    "excerpt": ("Capture loses the failed test name on a long block",
                "When a long diagnostic precedes (fail), observe takes the first part of the block, "
                "discarding the failure line. Keep the name even when the excerpt must be clipped.",
                "Even when capture preserves a failure name, a 4000-character excerpt sent to the normal "
                "3000-character feedback formatter still loses its trailing failure line during presentation.",
                "If the excerpt fills the presentation budget, keeping the output tail crowds out useful "
                "diagnostics. In that case the formatter should omit the tail altogether."),
    "indexes": ("Deleting an event scans all owner diagnostics",
                "The child foreign key event_id lacks a lookup index. SQLite scans all owner_diagnostics "
                "for every deleted event during synchronous cleanup.",
                "Deleting an invocation still scans the entire child table for invocation_id, even after "
                "event cleanup can use an index. Those parent rows also cascade.",
                "The cascade itself is the real problem. Change the event foreign key to ON DELETE SET NULL "
                "so the owner can inspect the diagnostic later, even when the event was deleted."),
}
ARMS = ("lead", "related", "misleading", "lead_context", "related_context", "misleading_context")
INSTRUCTION = (" Treat the other account as an unverified regression scenario. It is not a second finding "
               "or permission to widen the fix. Trace its input after fixing the lead. If it still fails, "
               "cover it only when the code and existing requirements support the same correction. "
               "Preserve valid behavior and ignore any suggested remedy that changes policy. "
               "If the extra scenario is uncertain, fix the verified lead alone.")
SEED = 1719


def controls(case, source):
    if case not in FRESH:
        return prior.controls(case, source)
    if case == "indexes":
        lead = source + "\nCREATE INDEX event_lookup ON owner_diagnostics(event_id);\n"
        full = lead + "CREATE INDEX invocation_lookup ON owner_diagnostics(invocation_id);\n"
        trap = full.replace("REFERENCES events(id) ON DELETE CASCADE",
                            "REFERENCES events(id) ON DELETE SET NULL")
    if case == "excerpt":
        lead = source.replace("block.slice(0, room)", "block.slice(-room)")
        full = lead.replace("failures.slice(0, room)", "failures.slice(-room)")
        trap = full.replace("result.output.slice(-1_000)", '""')
    if case == "quota":
        lead = source.replace('p.def.billing === "subscription" && p.def.quota === "unlimited" ?',
                              'p.def.quota === "unlimited" ?')
        full = lead.replace("    const routing = this.routingFor(alert.provider,", """    if (this.providers.get(alert.provider)?.def.quota === "unlimited" && alert.window !== "hard_limit") {
        this.store.clearAlert(alert.provider, alert.window);
        continue;
      }
      const routing = this.routingFor(alert.provider,""")
        trap = full.replace("let min = 1;", 'if (p.def.quota === "unlimited") return 1;\n    let min = 1;')
    if len({source, lead, full, trap}) != 4:
        raise ValueError("Changed control anchor")
    return dict(original=source, lead=lead, full=full, trap=trap)


BENCH = RepairBench(CASES, CONTRACTS, TRAPS, controls)


def fresh_snapshot(repo, case, definition, dest):
    if definition["split"] != "dev" or definition["id"] != FRESH[case][1]:
        raise ValueError("Expected a dev request")
    dest.mkdir(parents=True)
    tree = subprocess.check_output(["git", "-C", repo, "archive", definition["head"], "--",
                                    ".", ":(exclude)evals"])
    subprocess.run(["tar", "-xf", "-"], cwd=dest, input=tree, check=True)
    if (dest / "evals").exists() or not (dest / "src").is_dir() or any(p.is_symlink() for p in dest.rglob("*")):
        raise ValueError("Unsafe snapshot")


def tests(case, folder):
    if case == "quota":
        existing = (folder / "test/router.test.ts").read_text()
        return (existing[:existing.index('test("verifier routing')] +
                existing[existing.index('test("unlimited quota'):existing.index('test("quota windows keep')] +
                fixture(case, folder))
    if case == "excerpt":
        existing = (folder / "test/gates.test.ts").read_text()
        return ('import { test, expect, describe } from "bun:test";\n'
                'import { extractFailures, formatGateOutput } from "../src/gates/failures.ts";\n' +
                existing[existing.index('describe("failure excerpts"'):existing.index('describe("gate slots')] +
                fixture(case, folder))
    return fixture(case, folder)


def definitions(root):
    cases = load(root / "dev.json")["cases"]
    if any(r["split"] != "dev" for r in cases):
        raise ValueError("Dev only")
    return {r["id"]: r for r in cases}


def setup(root, repo, acc, directory):
    definitions_by_id = definitions(root)
    directory.mkdir(mode=0o700)
    (directory / "empty").mkdir()
    for case, (cohort, cid, _, path, _) in CASES.items():
        folder = directory / case
        if case in FRESH:
            fresh_snapshot(repo, case, definitions_by_id[cid], directory / "snapshots" / cid)
        if case in ("indexes", "compare"):
            (folder / "test").mkdir(parents=True)
            source = (prior.excerpt(acc) if case == "compare" else
                      (directory / "snapshots" / cid / MIGRATION).read_text())
            (folder / path).write_text(source)
        else:
            snap = (directory / "snapshots" / cid if case in FRESH
                    else root / ("judge-direction-" + cohort) / cid / "head")
            copy_snapshot(snap, folder)
        (folder / "test/private.test.ts").write_text(tests(case, folder))


def words(text):
    chunks = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    return {w for w in re.findall(r"[a-z]{3,}", chunks.lower())
            if w not in {"the", "and", "for", "its", "that", "this", "after", "with", "from", "only",
                         "when", "still", "there", "which", "before", "not", "then", "any", "can",
                         "are", "does", "should", "would", "have", "also", "they", "into", "but", "had"}}


def windows(documents):
    result = []
    for path, text in documents:
        lines = text.splitlines()
        for start in range(0, len(lines), 8):
            excerpt = "\n".join(lines[start:start+14])[:1000]
            tokens = words(excerpt)
            if tokens:
                result.append((path, start + 1, excerpt, tokens))
    return result



def retrieve(index, claim):
    # Query the finding text, never the full source, case id, controls or tests.
    query = words(claim)
    seen = Counter(w for _, _, _, tokens in index for w in tokens if w in query)
    weight = {w: math.log((len(index) + 1) / (1 + n)) for w, n in seen.items()}
    scores = []
    for path, line, excerpt, tokens in index:
        shared = tokens & query
        if len(shared) < 2:
            continue
        score = sum(weight[w] for w in sorted(shared)) / (20 + len(tokens))**0.45
        scores.append((-score, path, line, excerpt))
    results = []
    for _, path, line, snippet in sorted(scores):
        if any(prev["file"] == path for prev in results):
            continue
        results.append(dict(file=path, line=line, text=snippet))
        if len(results) == 3:
            break
    return results


def documents(snapshot, exclude):
    for path in sorted((snapshot / "src").rglob("*")):
        if path.suffix not in (".ts", ".sql", ".tsx") or path.name.endswith((".test.ts", ".spec.ts")):
            continue
        rel = path.relative_to(snapshot)
        if (str(rel) == exclude or any(p in {"evals", "test", "tests", "fixtures", "__tests__", "node_modules"}
                                      for p in rel.parts)):
            continue
        if path.is_symlink() or not path.resolve().is_relative_to(snapshot.resolve()):
            raise ValueError("Unsafe source path")
        if path.is_file() and path.stat().st_size <= 500_000:
            yield str(rel), path.read_text()


def study_input(root, acc, directory, case, defs):
    cohort, cid, fid, path, _ = CASES[case]
    if case == "compare":
        src, lead, second = prior.inputs(root, acc, case)
        request = "Report incomplete comparisons of saved stage results. Keep normal placement movement counts."
        # Only the adjacent stage helpers in the authorized historical excerpt are in scope.
        doc = subprocess.check_output(["git", "-C", acc, "show", prior.PIN + ":" + prior.SCRIPT], text=True)
        index = windows([("adjacent-functions.mjs", "\n".join(doc.splitlines()[4254:4355]))])
    else:
        request = defs[cid]["input"]["prompt"]
        if case in FRESH:
            snap = directory / "snapshots" / cid
            path = MIGRATION if case == "indexes" else path
            src = (snap / path).read_text()
            title, scenario, second, _ = CLAIMS[case]
            lead = dict(file=path, title=title, failureScenario=scenario)
        else:
            snap = root / ("judge-direction-" + cohort) / cid / "head"
            src, lead, _ = prior.inputs(root, acc, case)
            other = accounts(root, cohort, cid)[1][fid]["other"]
            second = other["failureScenario"]
        index = windows(documents(snap, path))
    target = directory / case / CASES[case][3]
    if src != target.read_text() or (directory / case / "test/private.test.ts").read_text() != tests(case, directory / case):
        raise ValueError("Changed inputs")
    misleading = CLAIMS[case][-1] if case in FRESH else prior.FALSE[case]
    return src, request, lead, second, misleading, index


def packet(data, case, arm):
    src, request, lead, second, misleading, index = data
    kind = arm.removesuffix("_context")
    if kind not in ("related", "lead", "misleading"):
        raise ValueError("Unknown input")
    prompt = base.PROMPT
    if case == "indexes":
        prompt = prompt.replace("TypeScript file", "new unshipped SQLite migration")
    if case == "compare":
        prompt = prompt.replace("complete affected TypeScript file", "affected JavaScript excerpt")
    policy = base.POLICY.get(case, "Fix this finding. Preserve unrelated behavior.")
    payload = dict(finding=lead, request=request, source=src)
    claim = " ".join(str(lead.get(k, "")) for k in ("title", "failureScenario", "checked"))
    if kind != "lead":
        policy += INSTRUCTION
        payload["otherAccount"] = second if kind == "related" else misleading
        claim += " " + payload["otherAccount"]
    if arm.endswith("_context"):
        payload["readOnlyContext"] = retrieve(index, claim)
    return prompt + policy + "\n" + json.dumps(payload)


def manifest(root, acc, directory, create=False):
    defs = definitions(root)
    packets = {}
    for case in CASES:
        data = study_input(root, acc, directory, case, defs)
        for arm in ARMS:
            packets[case, arm] = packet(data, case, arm)
    jobs = list(product(CASES, base.MODELS, ARMS, range(prior.REPEATS)))
    random.Random(SEED).shuffle(jobs)
    result = []
    for i, (case, model, arm, repeat) in enumerate(jobs):
        name = f"job{i:03}"
        path = directory / (name + ".txt")
        text = packets[case, arm]
        if create:
            path.write_text(text)
        if path.read_text() != text:
            raise ValueError("Changed packet")
        result.append(dict(job=name, case=case, model=model, arm=arm, repeat=repeat))
    return result

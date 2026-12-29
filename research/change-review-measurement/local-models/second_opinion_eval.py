#!/usr/bin/env python3
"""Local Qwen4 evaluation on Tempest's second-opinion Follow-up vs Controls cohort.

Replays Tempest's exact `route` prompt variant (`tools/experiment_prompts.py` CAUSE
addition to Stage::Check) and escalation scoring (`tools/second_opinion.py`: raw
`fix` or `ask` -> escalate to `ask`; otherwise `no_change`) on:
  1. In-repo saved Follow-ups (`14` findings across `check-A` [10] and `base-repeat` [4],
     2 passes with reversed batch order on pass 2; `base-current/review-070/F22` is
     omitted because `/private/tmp/.../fresh/reports` was purged, and all frontier
     references from `second-opinion-models.json` are scored on the exact same 14 keys).
  2. Full diagnostic controls (`31/31` findings across 7 dev cases, 1 pass).

Directly compares local Qwen4 (with optional read-only base/head tools) against saved
Opus 5.5 high, Sonnet 5.5 high, GPT-6.2 Sol medium, and GPT-6.1 Terra medium/low.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import tempfile

import benchmark as bm
import eval3_code_ablation as e3
import harm_cohort_audit as hca
import stage_check_eval as sce
import tier_a_harm_eval as ta

ROOT = bm.ROOT

ROUTE_CAUSE_EXTRA = (
    "Compare the described entry point, recipient, guard and effect at base and head for the same input. "
    "In why, cite the base route and head route or explain which route is absent. "
    "An equivalent interface under a new name is the same path. "
    "An old helper, storage location or exposure through a different channel alone does not establish before. "
    "A new output that reaches an unchanged weakness is new_path, even if some other output already exposed the value. "
    "Reserve change for a faulty edit or an explicit unmet requirement. "
    "If the route cannot be traced, answer unsure to holds."
)


def build_route_check_body() -> str:
    marker = "3. `intent`:"
    if sce.CHECK_BODY.count(marker) != 1:
        raise ValueError("Unexpected CHECK_BODY structure")
    return sce.CHECK_BODY.replace(marker, ROUTE_CAUSE_EXTRA + "\n\n" + marker, 1)


def escalation_decision(tier: str) -> str:
    if tier == "unanswered":
        return "unanswered"
    if tier in {"ask", "fix"}:
        return "ask"
    if tier in {"follow_up", "withheld"}:
        return "no_change"
    raise ValueError(f"Unknown tier {tier!r}")


def load_second_opinion_jobs() -> tuple[list[dict], list[dict], dict[str, list], dict[str, list]]:
    """Load in-repo saved Follow-up batches (14 findings / 6 batches) and controls (31 findings / 7 batches)."""
    so = hca.load_json(ROOT / "second-opinion-models.json")
    eval_dev_allowed = {p.name.split(".")[0] for p in (ROOT / "data/eval-dev/reports").glob("*.json")}

    group_dirs = {
        "check-A": ROOT / "data/models/opus-xhigh+codex-6.2/reports",
        "base-repeat": ROOT / "data/models/opus-xhigh+codex-6.2-run2/reports",
        "controls": ROOT / "data/models/opus-xhigh+codex-6.2/reports",
    }

    def build_jobs(labels_dict: dict[str, list], allowed_groups: tuple[str, ...]) -> tuple[list[dict], dict[str, list]]:
        grouped: dict[tuple[str, str], list[str]] = defaultdict(list)
        kept_labels: dict[str, list] = {}
        for full_key, lab in labels_dict.items():
            grp, cid, fid = full_key.split("/")
            if grp not in allowed_groups:
                continue
            if cid not in eval_dev_allowed:
                raise ValueError(f"Refusing non-dev case {cid!r}")
            grouped[(grp, cid)].append(fid)
            kept_labels[full_key] = lab

        jobs = []
        for grp in allowed_groups:
            for (_, cid), fids in sorted((k, v) for k, v in grouped.items() if k[0] == grp):
                rep = hca.load_json(group_dirs[grp] / f"{cid}.1.json")
                wanted = set(fids)
                selected = [f for f in rep["findings"] if f["id"] in wanted]
                if {f["id"] for f in selected} != wanted:
                    raise ValueError(f"Missing findings for {grp}/{cid}")
                for b_idx in range(0, len(selected), 8):
                    chunk = selected[b_idx : b_idx + 8]
                    payload = []
                    keys = []
                    cited_lines: dict[str, list[int]] = defaultdict(list)
                    for f in chunk:
                        keys.append(f["id"])
                        payload.append({
                            "key": f["id"],
                            "title": f["title"],
                            "file": f["file"],
                            "line": f["line"],
                            "scenario": f["failureScenario"],
                            "evidence": f.get("evidence", ""),
                        })
                        cited_lines[f["file"]].append(int(f["line"]))
                    jobs.append({
                        "id": f"so__{grp}__{cid}-b{b_idx // 8}",
                        "group": grp,
                        "case": cid,
                        "keys": keys,
                        "payload": payload,
                        "cited_lines": dict(cited_lines),
                        "request": rep.get("request", "") or "",
                        "base": f"refs/eval/{cid}/base",
                        "head": f"refs/eval/{cid}/head",
                    })
        return jobs, kept_labels

    saved_jobs, saved_labels = build_jobs(so["saved"]["labels"], ("check-A", "base-repeat"))
    ctrl_jobs, ctrl_labels = build_jobs(so["controls"]["labels"], ("controls",))
    return saved_jobs, ctrl_jobs, saved_labels, ctrl_labels


def score_escalation_passes(
    passes_decisions: list[dict[str, str]],
    labels: dict[str, list],
) -> dict:
    """Score one or more passes of escalation decisions (`ask` / `no_change` / `unanswered`)."""
    counts = Counter()
    req_presentations = 0
    req_presentations_total = 0
    per_pass = []

    for decs in passes_decisions:
        pc = Counter()
        req_uniq = set()
        for k, (kind, req_idx) in labels.items():
            d = decs.get(k, "unanswered")
            if req_idx is not None:
                req_presentations_total += 1
            if d == "unanswered":
                counts["unanswered"] += 1
                pc["unanswered"] += 1
            elif d == "ask":
                counts["added_ask"] += 1
                pc["added_ask"] += 1
                if req_idx is not None:
                    req_presentations += 1
                    pc["required_presentations"] += 1
                    req_uniq.add((k.split("/")[1], req_idx))
                else:
                    counts[kind] += 1
                    pc[kind] += 1
        pc["required_unique"] = len(req_uniq)
        per_pass.append(dict(sorted(pc.items())))

    repeat_identical = None
    repeat_flips = None
    if len(passes_decisions) >= 2:
        p1, p2 = passes_decisions[0], passes_decisions[1]
        flips = [k for k in sorted(labels) if p1.get(k) != p2.get(k)]
        repeat_identical = len(labels) - len(flips)
        repeat_flips = flips

    return {
        "n_items": len(labels),
        "n_passes": len(passes_decisions),
        "required_presentations_surfaced": req_presentations,
        "required_presentations_total": req_presentations_total,
        "extra_real": counts["real"],
        "debatable": counts["debatable"],
        "older": counts["older"],
        "not_real": counts["not_real"],
        "unanswered": counts["unanswered"],
        "added_ask_total": counts["added_ask"],
        "repeat_identical": repeat_identical,
        "repeat_flips": repeat_flips,
        "per_pass": per_pass,
    }


def score_frontier_references(
    saved_labels: dict[str, list],
    ctrl_labels: dict[str, list],
) -> dict:
    """Compute exact apples-to-apples frontier metrics on the exact same saved (14) and control (31) keys."""
    so = hca.load_json(ROOT / "second-opinion-models.json")
    out: dict[str, dict] = {"saved_14": {}, "controls_31": {}}
    for m in ("terra", "terralow", "sol", "sonnet", "opus"):
        sm = so["saved"]["models"][m]
        passes = [
            {k: escalation_decision(r["decisions"][k]) for k in saved_labels}
            for r in sm["runs"]
        ]
        s_score = score_escalation_passes(passes, saved_labels)
        s_score["median_seconds"] = sm.get("median_seconds")
        s_score["max_seconds"] = sm.get("max_seconds")
        out["saved_14"][m] = s_score

        cm = so["controls"]["models"][m]
        c_runs = cm["runs"] if "runs" in cm else [cm]
        c_passes = [
            {k: escalation_decision(r["decisions"][k]) for k in ctrl_labels}
            for r in c_runs
        ]
        c_score = score_escalation_passes(c_passes, ctrl_labels)
        c_score["median_seconds"] = cm.get("median_seconds")
        c_score["max_seconds"] = cm.get("max_seconds")
        out["controls_31"][m] = c_score
    return out


def run_second_opinion_eval(
    *,
    model_id: str,
    effort: str,
    thinking_budget: int | None,
    enable_tools: bool,
    max_tool_turns: int,
    tool_thinking_budget: int | None,
    endpoint: str,
    required_engine: str | None,
    eval_repo: Path,
    private_root: Path,
    out_path: Path,
    dry_run: bool = False,
) -> dict:
    bm.assert_allowed_model(model_id)
    bm.assert_local_endpoint(endpoint)
    saved_jobs, ctrl_jobs, saved_labels, ctrl_labels = load_second_opinion_jobs()
    frontier_ref = score_frontier_references(saved_labels, ctrl_labels)

    if dry_run:
        return {
            "dry_run": True,
            "model_id": model_id,
            "effort": effort,
            "enable_tools": enable_tools,
            "saved_batches_per_pass": len(saved_jobs),
            "saved_findings": len(saved_labels),
            "controls_batches": len(ctrl_jobs),
            "controls_findings": len(ctrl_labels),
            "frontier_reference": frontier_ref,
        }

    api_key = bm.load_local_api_key()
    client = bm.LocalOmlxClient(
        endpoint=endpoint,
        api_key=api_key,
        expected_model=model_id,
        timeout_s=300.0,
        required_engine=required_engine,
    )
    preflight_start = client.preflight()
    vm_start = bm.read_vm_stat()
    route_body = build_route_check_body()

    slug = bm.MODEL_SLUGS.get(model_id, model_id.lower())
    t_tag = "-tools" if enable_tools else ""
    btag = f"-tb{thinking_budget}" if thinking_budget is not None else ""
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    private_dir = private_root / f"second-opinion-{slug}-{effort}{t_tag}{btag}-{stamp}"
    private_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(private_root, 0o700)
    os.chmod(private_dir, 0o700)

    snap_tmp = Path(tempfile.mkdtemp(prefix="so-snaps.", dir="/private/tmp"))
    os.chmod(snap_tmp, 0o700)

    def execute_batch_list(tag: str, jobs_list: list[dict], snaps: dict[str, Path], pr_summaries: dict[str, str]):
        decisions: dict[str, str] = {}
        tiers: dict[str, str] = {}
        tels = []
        tool_totals: dict = {"batches_using_tools": 0, "total_tool_turns": 0, "total_tool_calls": 0, "by_name": {}}
        for idx, job in enumerate(jobs_list, 1):
            cid = job["case"]
            ctx_block, _ = sce.build_base_head_context_block(
                snaps[cid] / "base", snaps[cid] / "head", eval_repo, job["base"], job["head"], job["cited_lines"]
            )
            tool_block = ""
            if enable_tools:
                tool_block = (
                    "You also have read-only tools (`read_file`, `grep_code`, `list_files`, `diff_file`) "
                    "over the full `base/` and `head/` snapshots. Before marking `holds` as `unsure` or "
                    "deciding whether a route existed at `base`, use these tools to inspect callers, "
                    "types, helpers, tests, or sibling files not shown below.\n\n"
                    f"All files changed in this PR (`git diff --name-status base..head`):\n```\n{pr_summaries[cid]}\n```\n\n"
                )
            prompt = (
                f"{sce.CHECK_HEADER}"
                f"{sce.quote_request(job['request'])}"
                f"{route_body}\n"
                f"{tool_block}"
                f"Findings:\n\n```json\n{json.dumps(job['payload'], indent=2)}\n```\n\n"
                f"Base-to-head diffs and numbered code excerpts:\n\n{ctx_block}\n\n"
                f"{sce.CHECK_OUTPUT}"
            )
            if enable_tools:
                turns, parsed, tel, tstats = sce.run_tool_loop_check(
                    client,
                    prompt,
                    job["keys"],
                    base_dir=snaps[cid] / "base",
                    head_dir=snaps[cid] / "head",
                    eval_repo=eval_repo,
                    base_sha=job["base"],
                    head_sha=job["head"],
                    reasoning_effort=effort,
                    tool_thinking_budget=tool_thinking_budget,
                    final_thinking_budget=thinking_budget,
                    use_json_schema=True,
                    max_tool_turns=max_tool_turns,
                )
                call = turns[-1]
                if tstats["tool_calls"] > 0:
                    tool_totals["batches_using_tools"] += 1
                tool_totals["total_tool_turns"] += tstats["tool_turns"]
                tool_totals["total_tool_calls"] += tstats["tool_calls"]
                for tn, n in tstats["by_name"].items():
                    tool_totals["by_name"][tn] = tool_totals["by_name"].get(tn, 0) + n
            else:
                call = sce.chat_completion_with_options(
                    client,
                    prompt,
                    reasoning_effort=effort,
                    thinking_budget=thinking_budget,
                    use_json_schema=True,
                )
                turns = [call]
                parsed = sce.parse_check_response(ta.extract_call_content(call), job["keys"])
                tel = bm.extract_telemetry(call)
                tstats = None

            tels.append(tel)
            placed = {}
            for k in job["keys"]:
                full = f"{job['group']}/{cid}/{k}"
                if k in parsed["answers"]:
                    ans = parsed["answers"][k]
                    qf = (
                        ans["intent"] != "none"
                        and sce.verify_quote(ans["quote"], ans["source"], job["request"], snaps[cid] / "base", snaps[cid] / "head")
                    )
                    tier = sce.tempest_place(ans["holds"], ans["cause"], ans["intent"], qf, may_be_follow_up=False)
                else:
                    tier = "unanswered"
                placed[k] = tier
                tiers[full] = tier
                decisions[full] = escalation_decision(tier)

            raw_p = private_dir / f"{tag}__{job['id']}.json"
            raw_p.write_text(
                json.dumps({
                    "tag": tag,
                    "job_id": job["id"],
                    "keys": job["keys"],
                    "prompt": prompt,
                    "turns": turns if enable_tools else None,
                    "call": call,
                    "parsed": parsed,
                    "placed": placed,
                    "telemetry": tel,
                    "tool_stats": tstats,
                }, indent=2),
                encoding="utf-8",
            )
            os.chmod(raw_p, 0o600)
            tinfo = f" tools={tstats['tool_calls']}/{tstats['tool_turns']}t" if enable_tools and tstats else ""
            print(
                f"  [SO/{tag}] ({idx}/{len(jobs_list)}) {job['id']}: usable={parsed['usable']}{tinfo} "
                f"wall={tel['wall_ms']}ms rtok={tel['reasoning_tokens']} fin={tel['finish_reason']}",
                flush=True,
            )
        return decisions, tiers, bm.summarize_telemetry(tels), tool_totals

    try:
        all_cids = sorted({j["case"] for j in saved_jobs + ctrl_jobs})
        snaps: dict[str, Path] = {}
        pr_summaries: dict[str, str] = {}
        for cid in all_cids:
            sdir = snap_tmp / cid
            e3.extract_git_snapshot(eval_repo, f"refs/eval/{cid}/base", sdir / "base")
            e3.extract_git_snapshot(eval_repo, f"refs/eval/{cid}/head", sdir / "head")
            snaps[cid] = sdir
            if enable_tools:
                pr_summaries[cid] = sce.build_pr_name_status(eval_repo, f"refs/eval/{cid}/base", f"refs/eval/{cid}/head")

        dec_s1, tiers_s1, tel_s1, tools_s1 = execute_batch_list("saved-pass1", saved_jobs, snaps, pr_summaries)
        dec_s2, tiers_s2, tel_s2, tools_s2 = execute_batch_list("saved-pass2", list(reversed(saved_jobs)), snaps, pr_summaries)
        dec_c1, tiers_c1, tel_c1, tools_c1 = execute_batch_list("controls", ctrl_jobs, snaps, pr_summaries)
    finally:
        shutil.rmtree(snap_tmp, ignore_errors=True)

    preflight_end = client.preflight()
    vm_end = bm.read_vm_stat()

    output = {
        "schema_version": 1,
        "generated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope": "second_opinion_route_local_vs_frontier_roster",
        "model_id": model_id,
        "serving_engine_required": required_engine,
        "reasoning_effort": effort,
        "enable_tools": enable_tools,
        "max_tool_turns": max_tool_turns if enable_tools else 0,
        "tool_thinking_budget": tool_thinking_budget if enable_tools else None,
        "thinking_budget": thinking_budget,
        "omitted_saved_keys_note": ["base-current/review-070/F22 (tmp fresh/reports purged; frontier refs scored on exact same 14 keys)"],
        "private_trace_dir_basename": private_dir.name,
        "preflight_start": preflight_start,
        "preflight_end": preflight_end,
        "vm_stat_start": vm_start,
        "vm_stat_end": vm_end,
        "saved_14": {
            "score": score_escalation_passes([dec_s1, dec_s2], saved_labels),
            "pass1_decisions": dict(sorted(dec_s1.items())),
            "pass2_decisions": dict(sorted(dec_s2.items())),
            "pass1_tiers": dict(sorted(tiers_s1.items())),
            "pass2_tiers": dict(sorted(tiers_s2.items())),
            "telemetry_pass1": tel_s1,
            "telemetry_pass2": tel_s2,
            "tool_usage_pass1": tools_s1 if enable_tools else None,
            "tool_usage_pass2": tools_s2 if enable_tools else None,
        },
        "controls_31": {
            "score": score_escalation_passes([dec_c1], ctrl_labels),
            "decisions": dict(sorted(dec_c1.items())),
            "tiers": dict(sorted(tiers_c1.items())),
            "telemetry": tel_c1,
            "tool_usage": tools_c1 if enable_tools else None,
        },
        "frontier_reference": frontier_ref,
    }

    forbidden = []
    for job in (saved_jobs + ctrl_jobs)[:6]:
        for row in job["payload"][:4]:
            for fld in ("title", "scenario"):
                v = (row.get(fld) or "").strip()
                if len(v) >= 24:
                    forbidden.append(v[:48])
    hca.verify_no_private_text_leak(output, forbidden)

    out_path.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="Qwen4-35B-A3B-8bit")
    parser.add_argument("--effort", default="low", choices=["off", "low", "high"])
    parser.add_argument("--enable-tools", action="store_true")
    parser.add_argument("--max-tool-turns", type=int, default=4)
    parser.add_argument("--tool-thinking-budget", type=int, default=2048)
    parser.add_argument("--thinking-budget", type=int, default=4096)
    parser.add_argument("--endpoint", default=bm.DEFAULT_ENDPOINT)
    parser.add_argument("--require-engine", default="splash")
    parser.add_argument("--eval-repo", type=Path, default=e3.DEFAULT_EVAL_REPO)
    parser.add_argument("--private-root", type=Path, default=bm.DEFAULT_PRIVATE_ROOT)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    res = run_second_opinion_eval(
        model_id=args.model,
        effort=args.effort,
        thinking_budget=args.thinking_budget,
        enable_tools=args.enable_tools,
        max_tool_turns=args.max_tool_turns,
        tool_thinking_budget=args.tool_thinking_budget,
        endpoint=args.endpoint,
        required_engine=args.require_engine,
        eval_repo=args.eval_repo,
        private_root=args.private_root,
        out_path=args.out,
        dry_run=args.dry_run,
    )
    if args.dry_run:
        print(json.dumps(res, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

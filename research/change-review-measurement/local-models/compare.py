#!/usr/bin/env python3
"""Compare local model results JSON files against saved cloud stage baselines."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def load(path: Path) -> dict:
    return json.loads(path.read_text())


def format_harm_table(local_docs: list[dict]) -> str:
    cr = load(ROOT / "corrected-ranking.json")["reconstructed"]
    lines = [
        "### Harm Ranking (17 dev reports, 18 batches, 80 Ask first findings)",
        "",
        "| Run | Mode | Serious | Of 5 agreed serious | Agreed limited FP / answered (unans) | Of 33 split (unans) | Top-3 (/5) | Older serious (/9) | Unusable (batches / findings) | ID refs | Median batch | p95 batch | Gen tok/s |",
        "|---|---|---:|---:|---|---|---:|---:|---|---:|---:|---:|---:|",
    ]
    cloud_labels = {
        "haiku1": "Claude Haiku 5.5 high (1)",
        "haiku2": "Claude Haiku 5.5 high (2)",
        "sonnet1": "Claude Sonnet 5.5 high",
        "opus1": "Claude Opus 5.5 xhigh (1)",
        "opus2": "Claude Opus 5.5 xhigh (2)",
    }
    cloud_older = {"haiku1": 6, "haiku2": 6, "sonnet1": 6, "opus1": 5, "opus2": 5}
    for key, label in cloud_labels.items():
        r = cr["runs"][key]
        bg = r["by_group"]
        agr_s = bg["shared"].get("serious as serious", 0) + bg["restored"].get("serious as serious", 0)
        agr_l_fp = bg["shared"].get("limited as serious", 0) + bg["restored"].get("limited as serious", 0)
        split_s = bg["shared"].get("disputed as serious", 0) + bg["restored"].get("disputed as serious", 0)
        med_s = r["median_batch_ms"] / 1000.0
        lines.append(
            f"| {label} | cloud+tools | {r['serious']} | {agr_s}/5 | {agr_l_fp}/42 (0) | {split_s}/33 (0) "
            f"| {r['top3']}/5 | {cloud_older[key]}/9 | 0/18 (0) | {len(r['missing_or_reference'])} | {med_s:.1f} s | — | — |"
        )
    for doc in local_docs:
        mid = doc["model_id"]
        for rname, run in sorted(doc.get("runs", {}).items()):
            if run.get("stage") != "harm":
                continue
            sc = run["score"]
            tel = run["telemetry"]
            bg = sc["by_group"]
            lim_unans = bg["shared"].get("limited as unusable", 0) + bg["restored"].get("limited as unusable", 0)
            disp_unans = bg["shared"].get("disputed as unusable", 0) + bg["restored"].get("disputed as unusable", 0)
            lim_ans = sc["agreed_limited_total"] - lim_unans
            un_b = len(sc["unusable_batches"])
            lines.append(
                f"| {mid} ({rname}) | local text-only | {sc['marked_serious']} "
                f"| {sc['agreed_serious_hit']}/{sc['agreed_serious_total']} "
                f"| {sc['agreed_limited_fp']}/{lim_ans} ({lim_unans}) "
                f"| {sc['disputed_serious']}/{sc['disputed_total'] - disp_unans} ({disp_unans}) "
                f"| {sc['top3_agreed_serious']}/5 "
                f"| {sc['older_serious_defects_hit']}/{sc['older_serious_defects_total']} "
                f"| {un_b}/{sc['total_batches']} ({sc['unusable_findings']}) "
                f"| {sc['automated_checks']['missing_or_reference_count']} "
                f"| {tel['median_wall_s']:.1f} s "
                f"| {tel['p95_wall_s']:.1f} s "
                f"| {tel['median_generation_tps']:.1f} |"
            )
    return "\n".join(lines)


def format_postcheck_table(local_docs: list[dict]) -> str:
    lines = [
        "### Post-Check Duplicate Detection (16 stratified dev reports, exact SEPARATE prompt)",
        "",
        "| Run | Links | Agreed same | Partial (FP) | Disputed | Unjudged | Known Fix/Ask (/8) | Same-line Fix/Ask | Unusable | Rej edges | Median | p95 |",
        "|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|",
    ]
    # Add matched Opus baseline from first local postcheck run's embedded comparison
    opus_added = False
    for doc in local_docs:
        for run in doc.get("runs", {}).values():
            if run.get("stage") == "postcheck" and not opus_added:
                op = run["score"]["vs_opus_separate"]
                od = op["opus_decisions"]
                lines.append(
                    f"| Claude Opus 5.5 high (matched 16) | {op['opus_total']} | {od.get('same', 0)} "
                    f"| {od.get('partial', 0)} | {od.get('disputed', 0)} | 0 "
                    f"| {op['opus_known_conflicts_hit']}/8 | 7 same | 0 | 0 | 3.1 s* | — |"
                )
                opus_added = True
    for doc in local_docs:
        mid = doc["model_id"]
        for rname, run in sorted(doc.get("runs", {}).items()):
            if run.get("stage") != "postcheck":
                continue
            sc = run["score"]
            tel = run["telemetry"]
            dec = sc["decisions"]
            sl = ", ".join(f"{v} {k}" for k, v in sorted(sc["same_line_fix_ask_links"].items())) or "none"
            lines.append(
                f"| {mid} ({rname}) | {sc['total_links']} | {dec.get('same', 0)} "
                f"| {dec.get('partial', 0)} | {dec.get('disputed', 0)} | {dec.get('unjudged', 0)} "
                f"| {sc['known_conflicts_hit']}/{sc['known_conflicts_total']} | {sl} "
                f"| {len(sc['unusable_calls'])} | {sc['rejected_edges']} "
                f"| {tel['median_wall_s']:.1f} s | {tel['p95_wall_s']:.1f} s |"
            )
    return "\n".join(lines)


def format_pairing_table(local_docs: list[dict]) -> str:
    lines = [
        "### Cross-Reviewer Pairing (16 stratified dev reports, exact BASE prompt, identical-lead archive)",
        "",
        "| Run | Pairs | Mirrored | Non-mirrored | Recall (/87) | Precision | Exact reports (/16) | Unusable | Rej edges | Median | p95 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        "| Claude Opus 5.5 high (matched 16) | 87 | 87 | 0 | 1.000 | 1.000 | 16/16 | 0 | 0 | 2.6 s* | — |",
    ]
    for doc in local_docs:
        mid = doc["model_id"]
        for rname, run in sorted(doc.get("runs", {}).items()):
            if run.get("stage") != "pairing":
                continue
            sc = run["score"]
            tel = run["telemetry"]
            lines.append(
                f"| {mid} ({rname}) | {sc['total_cross_pairs']} | {sc['mirrored_pairs']} "
                f"| {sc['non_mirrored_pairs']} | {sc['recall_vs_shared']:.3f} | {sc['precision_vs_shared']:.3f} "
                f"| {sc['exact_report_matches_vs_opus_base']}/{sc['calls']} "
                f"| {len(sc['unusable_calls'])} | {sc['rejected_edges']} "
                f"| {tel['median_wall_s']:.1f} s | {tel['p95_wall_s']:.1f} s |"
            )
    return "\n".join(lines)


def format_unmerged_pairing_table(local_docs: list[dict]) -> str:
    lines = [
        "### Real-Input Unmerged Cross-Reviewer Pairing (7 dev reports, 0/30 identical wording, agreement vs recorded only)",
        "",
        "| Run | Order | Local links | Shared (/30) | Only recorded | Only local | Jaccard vs recorded | Exact cases (/7) | Safety-rel disag. (rec/loc) | Unusable | Rej edges | Median | p95 |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|",
    ]
    for doc in local_docs:
        mid = doc["model_id"]
        for rname, run in sorted(doc.get("runs", {}).items()):
            if run.get("stage") != "pairing-unmerged":
                continue
            sc = run["score"]
            ag = sc["agreement_vs_recorded"]
            dis = sc["disagreements"]
            tel = run["telemetry"]
            lines.append(
                f"| {mid} ({rname}) | {run.get('order', '?')} | {ag['local_total']} "
                f"| {ag['shared']}/{ag['recorded_total']} | {ag['only_recorded']} | {ag['only_local']} "
                f"| {ag['jaccard']:.4f} | {ag['exact_case_matches']}/{sc['calls']} "
                f"| {dis['only_recorded_safety_relevant']}/{dis['only_local_safety_relevant']} "
                f"| {len(sc['unusable_calls'])} | {sc['rejected_edges']} "
                f"| {tel['median_wall_s']:.1f} s | {tel['p95_wall_s']:.1f} s |"
            )
    stability_lines = []
    for doc in local_docs:
        for mode_label, key in (("off", "pairing_unmerged_off_stability"), ("low", "pairing_unmerged_low_stability")):
            st = doc.get(key)
            if st:
                stability_lines.append(
                    f"- **{doc['model_id']} (orig vs permuted, {mode_label}):** "
                    f"shared={st['shared']}, only_orig={st['only_orig']}, only_perm={st['only_perm']}, "
                    f"Jaccard={st['jaccard']:.4f}, exact_cases={st['exact_case_matches']}/{st['cases']}"
                )
    if stability_lines:
        lines.extend(["", "Order-permutation stability (remapped to original IDs):", *stability_lines])
    return "\n".join(lines)


def main() -> int:
    paths = sorted(HERE.glob("results-*.json"))
    if not paths:
        print("No results-*.json files found in", HERE, file=sys.stderr)
        return 1
    docs = [load(p) for p in paths]
    print(format_harm_table(docs))
    print()
    print(format_postcheck_table(docs))
    print()
    print(format_pairing_table(docs))
    print()
    print(format_unmerged_pairing_table(docs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

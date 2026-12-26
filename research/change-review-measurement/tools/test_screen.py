from unittest import TestCase

from claim_audit import DATA, classify, load
from screen import groups, recovery, route


def findings(case, arm="opus-xhigh+codex-6.2"):
    path = DATA / "models" / arm / "reports" / f"review-{case}.1.json"
    return {f["id"]: f for f in load(path)["findings"]}


class ScreenTests(TestCase):
    def test_evidence_audit_keeps_source_checks_separate(self):
        from evidence_audit import audit, matches
        self.assertTrue(matches("first sentence … second sentence", "// first sentence\n# second sentence"))
        self.assertFalse(matches("first sentence … missing sentence", "first sentence"))
        self.assertFalse(matches("too short", "too short"))
        result = audit()
        self.assertNotIn("file_quotes", result)
        self.assertEqual(result["counts"]["harm_explanations"], 699)
        self.assertEqual(result["counts"]["mentions_id"], sum(result["targets"].values()))
        self.assertEqual(result["targets"]["serious to fix"], 17)
        self.assertEqual(result["counts"]["reading_unverified"], 6)
        self.assertEqual(result["counts"]["stated_intent_unverified"], 9)

    def test_unnamed_at_same_line_gets_no_credit(self):
        f = findings("070")["F31"]
        labels = load(DATA / "labels.json")["cases"]["review-070"]
        self.assertEqual(classify(labels, f), ("real", 0))
        self.assertEqual(classify(labels, dict(f, title="another claim")), ("unknown", None))

    def test_conflicting_labels_are_unknown(self):
        f = findings("070")["F31"]
        match = dict(file=f["file"], titles=[f["title"]], verdict="real")
        self.assertEqual(classify([match, dict(match, recorded=1)], f), ("unknown", None))

    def test_route_needs_new_file_and_does_not_override_intent(self):
        f = findings("070")["F31"]
        self.assertTrue(route(f, {f["file"]}))
        self.assertFalse(route(f, set()))
        stated = dict(f, check=dict(f["check"], intent="stated"))
        self.assertFalse(route(stated, {f["file"]}))

    def test_recovery_does_not_reclassify_every_unusual_trigger(self):
        f = findings("050", "opus-xhigh+codex-6.2-run2")["F8"]
        self.assertTrue(recovery(f))
        self.assertFalse(recovery(dict(f, grounded=False)))
        self.assertFalse(recovery(dict(f, title="Unexpected formatting")))

    def test_different_tiers_are_separate(self):
        f = findings("070")
        self.assertEqual(len(list(groups([f["F13"], f["F20"]]))), 1)
        self.assertEqual(list(groups([f["F13"], dict(f["F20"], tier="ask")])), [])

    def test_conflict_screen_is_independent_of_wording_and_tier_order(self):
        from tier_conflicts import candidates
        fix = dict(id="F1", tier="fix", file="a.rs", line=4, reviewers=["Codex"],
                   title="The counter misses a late update", focused=True)
        ask = dict(id="F2", tier="ask", file="a.rs", line=4, reviewers=["Claude", "Codex"],
                   title="A concurrent write can be lost")
        self.assertEqual(list(candidates([ask, fix])), [(fix, ask)])
        for change in (dict(line=5), dict(file="b.rs"), dict(tier="follow_up"),
                       dict(reviewers=["Claude"]), dict(focused=True)):
            self.assertEqual(list(candidates([fix, dict(ask, **change)])), [])

    def test_conflict_screen_retains_ambiguous_pairs_and_negative_controls(self):
        from tier_conflicts import scan
        result = scan()
        self.assertEqual((result["reports"], result["cases"]), (119, 17))
        self.assertEqual((result["reports_with_pairs"], result["cases_with_pairs"]), (23, 11))
        self.assertEqual((result["pairs"], result["unique_at_line"]), (32, 28))
        self.assertEqual((result["title_matches"], result["with_corroboration"]), (6, 14))
        self.assertEqual(result["label_coverage"], dict(same_verdict=12, different_verdict=19,
                                                      unknown=1, shared_recorded_index=1))
        self.assertEqual(sum(result["reasons"].values()), result["pairs"])
        self.assertTrue(any(r["case"] == "review-050" and r["arm"] == "opus-xhigh+codex-6.2"
                            and (r["fix"], r["ask"]) == ("F3", "F5") for r in result["rows"]))

    def test_repair_comparison_hides_tiers_and_preserves_mapping(self):
        from collections import Counter
        from prepare_judging import packets
        from tier_conflicts import reports
        output, mapping = packets(None, "repairs")
        self.assertEqual((output, mapping), packets(None, "repairs"))
        source = {(arm, case, f["id"]): f for arm, case, fs in reports() for f in fs}
        seen, first = set(), set()
        counts = Counter()
        for case, rows in mapping.items():
            for key, (arm, left, right) in rows.items():
                pair = (arm, case, frozenset((left, right)))
                self.assertNotIn(pair, seen)
                seen.add(pair)
                a, b = (source[arm, case, fid] for fid in (left, right))
                if a["tier"] == b["tier"]:
                    counts["same_tier"] += 1
                else:
                    first.add(a["tier"])
                    distance = abs(a["line"] - b["line"])
                    self.assertLessEqual(distance, 3)
                    counts["near" if distance else "exact"] += 1
                for f, shown in zip((a, b), output[case][key], strict=True):
                    self.assertEqual(set(shown), {"file", "line", "title", "failureScenario", "evidence"})
                    self.assertEqual(shown["title"], f["title"])
        self.assertEqual(first, {"fix", "ask"})
        self.assertEqual(counts, {"same_tier": 40, "near": 26, "exact": 32})

    def test_ambiguous_title_matches_stay_separate(self):
        f = findings("070", "fable-xhigh+codex-6.3")
        pairs = list(groups([f["F1"], f["F6"], f["F9"]]))
        self.assertEqual([unique for _, _, unique in pairs], [False, False])

    def test_preview_preserves_every_entry_and_tier_in_seven_arms(self):
        from group_report import preview
        count = pairs = 0
        for arm in load(DATA.parent / "offline-screen.json"):
            if arm == "reading":
                continue
            for path in (DATA / "models" / arm / "reports").glob("*.json"):
                shown = [f for f in load(path)["findings"] if f["tier"] in {"fix", "ask"}]
                output = list(preview(shown))
                recovered = []
                for group in output:
                    for member in group["entries"]:
                        self.assertEqual(group["tier"], member["tier"])
                        recovered.append(member)
                self.assertCountEqual(shown, recovered)
                count += 1
                pairs += len(shown) - len(output)
        self.assertEqual((count, pairs), (119, 40))

    def test_defects_count_once_even_when_a_claim_is_repeated(self):
        from paired_stages import summarize
        out = summarize({
            "case/F1": ["fix", "real", 0],
            "case/F2": ["ask", "real", 0],
            "case/F3": ["fix", "real", 0],
            "case/F4": ["follow_up", "real", 1],
            "other/F1": ["ask", "real", 0],
        })
        self.assertEqual(out["fix_real"], 2)
        self.assertEqual(out["required_fix"], 1)
        self.assertEqual(out["required_shown"], 2)

    def test_delta_clusters_repeats_and_ignores_missing_answers(self):
        from stage_deltas import compare
        data = dict(columns=["label", "required_index", "A", "B", "T"], rows={
            "case/F1": ["real", 0, "fix", "ask", "ask"],
            "case/F2": ["real", 0, "fix", "ask", "ask"],
            "case/F3": ["real", 1, "fix", "fix", "unanswered"],
        })
        diff = compare(data, ["A", "B"], ["T"], ["case"], draws=100)
        self.assertEqual(diff["required_fix"], [-0.5] * 3)
        self.assertEqual(diff["required_shown"], [0] * 3)
        self.assertEqual(diff["real"], [-1] * 3)

    def test_second_opinion_caps_either_cause_at_ask(self):
        from second_opinion import promoted
        self.assertTrue(promoted("fix"))
        self.assertTrue(promoted("ask"))
        for tier in ("withheld", "follow_up", "unanswered"):
            self.assertFalse(promoted(tier))
        with self.assertRaises(ValueError):
            promoted("unexpected")

    def test_second_opinion_denominator_keeps_repeat_wordings_separate(self):
        from second_opinion import saved_labels
        labels = saved_labels()
        self.assertEqual(len(labels), 15)
        matches = [(key.split("/")[1], index) for key, (_, index) in labels.items()
                   if index is not None]
        self.assertEqual(len(matches), 4)
        self.assertEqual(len(set(matches)), 2)
        self.assertEqual({case for case, _ in matches}, {"review-070"})

    def test_unanswered_is_not_a_successful_rejection(self):
        from second_opinion import decision
        self.assertNotEqual(decision("unanswered"), decision("follow_up"))
        self.assertEqual(decision("fix"), decision("ask"))
        self.assertEqual(decision("withheld"), decision("follow_up"))

    def test_model_comparison_from_archived_decisions(self):
        """Check the selection evidence without the private snapshots or CLI outputs."""
        from statistics import median
        from second_opinion import decision, saved_labels

        study = load(DATA.parent / "second-opinion-models.json")
        saved = study["saved"]
        labels = saved_labels()
        self.assertEqual(saved["labels"], labels)
        self.assertEqual(set(saved["models"]), set(study["settings"]))
        stable = []
        for name, model in saved["models"].items():
            first, repeat = model["runs"]
            times = []
            for run in (first, repeat):
                answers = run["decisions"]
                self.assertEqual(answers.keys(), labels.keys())
                shown = [k for k in labels if decision(answers[k]) == "ask"]
                required = [(k.split("/")[1], labels[k][1]) for k in shown
                            if labels[k][1] is not None]
                self.assertEqual(len(shown), run["counts"]["added_ask"])
                self.assertEqual(len(required), run["counts"]["required_entries"])
                self.assertEqual(len(set(required)), run["counts"]["unique_required"])
                times.extend(ms for _, ms, _ in run["batches"])
            self.assertEqual(round(median(times) / 1000, 3), model["median_seconds"])
            changed = [k for k in labels if decision(first["decisions"][k])
                       != decision(repeat["decisions"][k])]
            self.assertEqual(changed, model["changed"])
            if not changed and "unanswered" not in first["decisions"].values():
                stable.append(name)
        self.assertEqual(stable, ["terra"])
        self.assertEqual(list(study["transfer"]["labels"].values()), [["disputed", None]])

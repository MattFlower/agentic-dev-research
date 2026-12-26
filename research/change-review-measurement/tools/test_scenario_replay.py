import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from scenario_replay import (CONTROLS, DATA, INSTRUCTION, RUNS, accounts, decode, inputs,
                             instrument, load, movements, read_run, safe_row)


def batch():
    answer = dict(key="F2", holds="yes", cause="change", intent="none", why="first issue",
                  extra=dict(relation="residual", why="an additional path"))
    response = dict(is_error=False, modelUsage={"claude-opus-5-5": {}},
                    result=json.dumps(dict(findings=[answer])))
    return dict(asked=["F2"], cost=dict(models=["claude-opus-5-5"]), printed=json.dumps(response))


class ReplayTests(TestCase):
    def test_does_not_replace_or_mutate_lead(self):
        lead = dict(id="F2", failureScenario="A", title="lead", severity="major",
                    reviewers=["Claude", "Codex"], check=dict(why="old"), evidence="quote")
        report = dict(findings=[lead])
        paired = {"F2": dict(other=dict(failureScenario="B", title="different", evidence="other"))}
        variant = inputs(report, paired, True)
        self.assertEqual(json.loads(variant["findings"][0].pop("failureScenario")), ["A", "B"])
        self.assertEqual(variant["findings"][0], {k: v for k, v in lead.items() if k != "failureScenario"})
        self.assertEqual(lead["failureScenario"], "A")
        self.assertEqual(inputs(report, paired, False), report)

    def test_only_prompt_function_in_a_copy_changes(self):
        source = ('pub fn check_prompt() { prompt.push_str(CHECK); format!("{CHECK_OUTPUT}", listed_json(findings)) }'
                  'pub fn route_check_prompt() { prompt.push_str(CHECK); }')
        out = instrument(source)
        self.assertIn(INSTRUCTION, out)
        self.assertIn('f["additionalScenario"]', out)
        self.assertEqual(out.split("pub fn route_check_prompt")[1], source.split("pub fn route_check_prompt")[1])
        with self.assertRaises(ValueError):
            instrument(out)

    def test_disallows_nondev_before_reading_reports(self):
        with TemporaryDirectory() as path:
            root = Path(path)
            (root / "dev.json").write_text(json.dumps(dict(cases=[dict(split="other")])))
            with self.assertRaisesRegex(ValueError, "only"):
                accounts(root, "pilot", "review-053")

    def test_answer_keys_and_structured_schema(self):
        b = batch()
        self.assertEqual(decode(b, True)["F2"]["extra"]["relation"], "residual")
        for broken in [dict(b, asked=["F1"]), dict(b, asked=["F2", "F2"]), dict(b, error="timeout"),
                       dict(b, cost={"models": ["other"]})]:
            with self.assertRaises(ValueError):
                decode(broken, True)
        with self.assertRaises(ValueError):
            decode(b, False)
        with self.assertRaises(ValueError):
            decode(dict(b, printed=b["printed"].replace("residual", "unexpected")), True)

    def test_batch_keys_checked_against_source_even_for_identical_omissions(self):
        with TemporaryDirectory() as path:
            root = Path(path)
            output = root / "scenarios/negative"
            for folder in ("paired", "separate1/runs"):
                (output / folder).mkdir(parents=True)
            source = {"findings": [{"id": "F2"}, {"id": "F16"}]}
            file = "review-053.1.json"
            (output / "paired" / file).write_text(json.dumps(source))
            run = dict(case="review-053", report="review-053.1", stage="check",
                       expected_ids=["F2"], placed={"F2": "fix"}, runs=[batch()])
            (output / "separate1/runs" / file).write_text(json.dumps(run))
            with patch("scenario_replay.controls", return_value=source), self.assertRaises(ValueError):
                read_run(root, "negative", "separate1", "review-053")

    def test_export_excludes_provider_text(self):
        result = safe_row(dict(decode(batch(), True)["F2"], placed="fix"))
        self.assertEqual(result, dict(holds="yes", cause="change", intent="none",
                                     placed="fix", relation="residual"))
        with self.assertRaises(ValueError):
            safe_row(dict(result, cause="unexpected"))

    def test_counts_directional_changes_independently_of_self_disagreement(self):
        row = {k: {"placed": "fix"} for k in RUNS}
        row["base1"] = {"placed": "ask"}
        changes = movements({"entry": row})
        self.assertEqual(changes["base1/base2"], {"ask to fix": 1})
        self.assertEqual(changes["base2/separate2"], {"fix to fix": 1})


class SavedScenarioTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.study = load(DATA.parent / "scenario-replay.json")

    def test_duplicate_requests_are_identified(self):
        groups = self.study["request_groups"]
        self.assertEqual(len(groups), 3)
        self.assertIn(["review-052", "review-053"], groups)

    def test_all_pairs_graded_blindly_and_replayed(self):
        from scenario_replay import summarize
        from decision_study import consensus
        for cohort, n in (("pilot", 8), ("new", 13)):
            result = self.study[cohort]
            entries = result["entries"]
            self.assertEqual(len(entries), n)
            self.assertEqual(result["summary"], summarize(entries))
            self.assertEqual(result["movements"], movements({k: e["arms"] for k, e in entries.items()}))
            for entry in entries.values():
                self.assertEqual(entry["consensus"], consensus(entry["direction"]))
                self.assertCountEqual(entry["arms"], RUNS)
                self.assertIn(entry["lead"], entry["pair"])
                for name, row in entry["arms"].items():
                    self.assertEqual("relation" in row, name.startswith("separate"))
                    self.assertEqual("retention" in row, "residual" in entry["direction"].values())
                    self.assertNotIn("why", row)

    def test_control_rejection_and_lead_are_distinct(self):
        entries = self.study["negative"]["entries"]
        self.assertEqual(set(entries), {"review-053/" + k for k in CONTROLS})
        for values in entries.values():
            self.assertEqual(set(values), {"separate1", "separate2"})
            for row in values.values():
                self.assertEqual(row["holds"], "yes")
                self.assertEqual(row["relation"], "unsupported")

    def test_preserve_disagreement_and_do_not_gate_with_relation(self):
        records = self.study["pilot"]["entries"]
        crash = records["review-053/F2"]["arms"]["separate1"]
        self.assertEqual(set(crash["retention"].values()), {"absent", "retained"})
        missing = records["review-053/F16"]["arms"]["separate1"]
        self.assertEqual(missing["relation"], "same")
        self.assertEqual(set(missing["retention"].values()), {"retained"})

    def test_new_sample_not_assumed_to_preserve_fix_authority(self):
        new = self.study["new"]
        self.assertEqual(new["movements"]["base2/separate2"]["ask to fix"], 2)
        self.assertEqual(new["movements"]["base1/separate1"], {"ask to ask": 1, "fix to fix": 12})
        disputed = new["entries"]["review-052/F2"]
        self.assertEqual(disputed["consensus"], "disputed")
        self.assertEqual(sum(new["summary"]["separate"]["placement"].values()), 26)

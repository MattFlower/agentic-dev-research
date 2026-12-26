from itertools import product
import json
from pathlib import Path
from unittest import TestCase

from repair_stress import ARMS, CASES, CONTRACT, FALSE, GUARD, TRAP, base, load, packet, summarize
from repair_router import NEEDS_MORE, route

ROOT = Path(__file__).resolve().parents[1]


class StressTests(TestCase):
    def test_only_the_extra_and_instruction_change(self):
        for case in CASES:
            lead = {"checked": "lead instruction"}
            data = ("untouched", lead, "real")
            raw = {arm: packet(data, case, arm) for arm in ARMS}
            original = json.loads(raw["lead"].splitlines()[-1])
            self.assertEqual(original, {"source": "untouched", "finding": lead})
            for arm, extra in [("checked", "real"), ("false", FALSE[case])]:
                self.assertEqual(raw["guarded_" + arm].replace(GUARD, ""), raw[arm])
                self.assertEqual(raw[arm].splitlines()[:-1], raw["lead"].splitlines()[:-1])
                obj = json.loads(raw[arm].splitlines()[-1])
                self.assertEqual(obj["finding"].pop("additionalCheck"), extra)
                self.assertEqual(obj, original)

    def test_broken_control_cannot_earn_credit(self):
        for case, (count, primary, guards, extra) in CONTRACT.items():
            self.assertIn(TRAP[case], guards)
            names = ["hidden " + key for key in sorted(primary | guards | {extra})]
            names += ["original " + str(i) for i in range(count - len(names))]
            raw = "".join(f"({'fail' if n == 'hidden '+TRAP[case] else 'pass'}) {n} [0.3ms]\n" for n in names)
            raw += f'ACTION="Inspect the closed PR."\n {count-1} pass\n 1 fail\n'
            row = base.classify(case, raw, 1, raw, contract=CONTRACT[case])
            self.assertTrue(row["primary"])
            self.assertEqual(row["secondary"], "pass")
            self.assertEqual(base.outcome(dict(row, typecheck=True)), "regression")

    def test_saved_rows_rebuild_metrics_and_controls(self):
        result = load(ROOT / "repair-stress.json")
        for key, value in summarize(result["rows"]).items():
            self.assertEqual(result[key], value)
        self.assertEqual(len({r["job"] for r in result["rows"]}), len(result["rows"]))
        for case, kind in product(CASES, ("original", "lead", "full", "trap")):
            row = result["controls"][case + "-" + kind]
            if kind == "trap":
                self.assertTrue(row["trap_failed"] and row["primary"])
                self.assertEqual(row["secondary"], "pass")
            else:
                base.validate_control(kind, row)

    def test_missing_trials_and_false_credit_rejected(self):
        rows = load(ROOT / "repair-stress.json")["rows"]
        for incomplete in [rows[:-1], rows[:-1] + rows[:1]]:
            with self.assertRaises(ValueError):
                summarize(incomplete)
        i = next(i for i, r in enumerate(rows) if r.get("trap_failed"))
        rows[i]["outcome"] = "complete"
        with self.assertRaises(ValueError):
            summarize(rows)

    def test_routing_is_reproducible_and_defaults_to_lead(self):
        study = load(ROOT / "repair-stress.json")
        for file in ("repair-router.json", "repair-router-context.json"):
            result = load(ROOT / file)
            screens = result["screens"]
            for rule, expected in result["strategies"].items():
                self.assertEqual(route(study["rows"], screens, rule), expected)
        with self.assertRaises(ValueError):
            route(study["rows"], screens[:-1], "both")
        split = [dict(s, decision="extend" if s["repeat"] == 0 else "uncertain") for s in screens]
        both = route(study["rows"], split, "both")
        self.assertEqual(both["missed"], len(NEEDS_MORE))
        self.assertEqual(both["extensions"], [])
        for arm in ("checked", "false"):
            self.assertEqual(both[arm], {k: v for k, v in study["arms"]["lead"].items() if k != "cases"})
            self.assertEqual(route(study["rows"], split, "first")[arm],
                             {k: v for k, v in study["arms"][arm].items() if k != "cases"})

    def test_followup_keeps_the_same_controls_and_reports_separately(self):
        original = load(ROOT / "repair-stress.json")
        follow = load(ROOT / "repair-context.json")
        for key, value in summarize(follow["rows"], followup=True).items():
            self.assertEqual(follow[key], value)
        for key, control in follow["controls"].items():
            self.assertEqual(control, original["controls"][key])
        with self.assertRaises(ValueError):
            summarize(original["rows"] + follow["rows"])

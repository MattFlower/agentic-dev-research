from unittest import TestCase

from partner_swap import HERE, both_orders, collisions, load, slots


class PartnerSwapTests(TestCase):
    def test_stable_misses_and_new_partners_are_not_reference_agreement(self):
        def change(ref, a, b):
            return dict(recorded=ref, original=a, permuted=b, other_pass_same_line=[])

        data = dict(counts={"no_alternative": 5}, changes=[
            change("B1", None, None), change("B2", "B8", "B8"),
            change("B3", "B3", None), change("B4", "B6", "B7"),
            change(None, None, "B9")])
        result = both_orders(data)
        self.assertEqual(result["reference"]["no_alternative"],
                         dict(stable_reference=1, stable_miss=1, stable_other=1,
                              one_order=1, neither_different=1))
        self.assertEqual(result["extra_links"], dict(both=1, original_only=1, permuted_only=2))

    def test_nemochonk_same_line_alternatives(self):
        summary = both_orders(load(HERE.parent / "partner-swap.json"))
        self.assertEqual(summary["reference"]["same_line_alternative"],
                         dict(stable_reference=6, one_order=5))
        self.assertEqual(summary["reference"]["no_alternative"], dict(stable_reference=19))
        self.assertEqual(summary["extra_links"], dict(both=1, original_only=0, permuted_only=6))

    def test_alternative_requires_both_passes_on_same_positive_line(self):
        def at(path, line, focused):
            return {"file": path, "line": line, "focused": focused}
        rows = dict(B1=at("x", 3, False), B2=at("x", 3, True), B3=at("x", 3, False),
                    B4=at("y", 3, True), B5=at("x", 4, True),
                    B6=at("x", 0, True), B7=at("x", 0, False))
        self.assertEqual(collisions(rows, "B1"), ["B2"])
        self.assertEqual(collisions(rows, "B2"), ["B1", "B3"])
        self.assertEqual(collisions(rows, "B6"), [])

    def test_reject_invalid_slots(self):
        for pairs in [[(1, 1), (1, 2)], [(1, 1), (2, 1)], [(3, 1)], [(1, 3)]]:
            with self.assertRaises(ValueError):
                slots(pairs, {1: {}, 2: {}}, {1: {}, 2: {}})

    def test_saved_interventions_are_independent(self):
        data = load(HERE.parent / "partner-swap.json")
        expected = dict(original=set(), numbered={"prose"}, todo={"todo"}, recap={"recap"},
                        combined={"prose", "todo", "recap"})
        self.assertEqual(set(data["controls"]), set(expected))
        for action, passed in expected.items():
            row = data["controls"][action]
            self.assertEqual(row, {key: "pass" if key in passed or key == "numbered" else "fail"
                                   for key in ("prose", "numbered", "todo", "recap")})
        swaps = [e for e in data["changes"] if e["recorded"]]
        self.assertEqual(len(swaps), data["counts"]["same_line_alternative_changed"])
        for edge in swaps:
            self.assertEqual(edge["recorded"], edge["original"])
            self.assertIn(edge["permuted"], edge["other_pass_same_line"])

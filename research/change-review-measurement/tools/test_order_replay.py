from unittest import TestCase, main

from order_replay import POLICIES, compare, positions


def finding(i, tier, harm=None, agreed=False, severity="major"):
    return dict(id=f"F{i}", tier=tier, severity=severity, corroborated=agreed, grounded=True, file="a.ts", line=i,
                check=dict(harm=harm) if harm else None)


class OrderTests(TestCase):
    LIST = [finding(1, "fix", agreed=True), finding(2, "fix"), finding(3, "ask", "serious"), finding(4, "ask", "limited", True),
            finding(5, "follow_up", "serious", True), finding(6, "withheld", agreed=True)]

    def test_each_policy(self):
        every = {f["id"] for f in self.LIST}
        order = lambda p: sorted(positions(self.LIST, every, p), key=positions(self.LIST, every, p).get)
        self.assertEqual(order("current"), ["F1", "F2", "F3", "F4", "F5"])
        self.assertEqual(order("agreement before harm"), ["F1", "F2", "F4", "F3", "F5"])
        self.assertEqual(order("agreed group first"), ["F1", "F4", "F2", "F3", "F5"])

    def test_counts_and_withheld_targets(self):
        got = compare([("r", self.LIST, {"F4", "F6"})])
        self.assertEqual((got["reproduced"], got["shown"], got["agreed"], got["targets"]), (1, 5, 3, 1))
        self.assertEqual([got["policies"][p]["median"] for p in POLICIES], [4, 3, 2])
        self.assertEqual(got["by_group"]["agreed group first"], {"r": {"earlier": 1}})

    def test_a_different_saved_order_is_noticed(self):
        self.assertEqual(compare([("r", self.LIST[::-1], set())])["reproduced"], 0)


if __name__ == "__main__":
    main()

import unittest
from bioneuron_bench import continual_induction as c


class Induction(unittest.TestCase):
    def test_ambiguity(self):
        for a in range(8):
            for b in range(8):
                possible = set(c.alternatives(a, b))
                self.assertEqual(len(possible), 4 if a*b % 2 else 1)
                self.assertEqual(possible, {((a+b) + i*(2 if a*b % 2 else 0)) % 8
                                            for i in range(4)})

    def test_intervention(self):
        for change in (True, False):
            decoy, info = [list(c.stream(7, 101, bit, change)) for bit in (False, True)]
            support = set()
            for event, matched in zip(decoy, info, strict=True):
                x, phase, _, y, _ = event
                self.assertEqual(y is not None, phase in (0, 1, 3))
                if phase != 1:
                    self.assertEqual(event, matched)
                if phase in (2, 5, 6, 8, 9):
                    self.assertNotIn(x, support)
                support.add(x)

    def test_counterfactual_h(self):
        x = (5, 1, 1)
        for law in range(4):
            model = c.Selector("select")
            for j in (1, 2, 3):
                model.learn((5, 0, j), j)
                model.learn((5, j, 0), j)
            model.learn((5, 3, 2), 5)
            self.assertIsNone(model.predict(x))
            model.learn((5, 3, 3), (6+2*law) % 8)
            self.assertEqual(model.predict(x), (2+2*law) % 8)

    def test_arms(self):
        r = {k: {m: c.evaluate(lambda _: c.Selector(m), 37, 93, k.startswith("info"),
                               k.endswith("change")) for m in c.METHODS} for k in c.CONDITIONS}
        c.check(r, 37)
        self.assertEqual(r["info_sham"]["bounded"]["peak_payload"], 640)
        r["info_change"]["ignore"]["stale"] = 0
        with self.assertRaises(ValueError):
            c.check(r, 37)

    def test_external(self):
        class External:
            def __init__(self, seed):
                self.n = 0
                self.last = None
            def predict(self, x):
                self.last = x
                return None
            def learn(self, x, y):
                if x != self.last:
                    raise ValueError()
                self.n += 1
            def payload_bytes(self):
                return self.n
        self.assertEqual(c.evaluate(External, 5, 77, True, False)["peak_payload"], 85)
        def decline(seed):
            raise c.Unsupported()
        self.assertEqual(c.evaluate(decline, 5, 71, False, False)["status"], "unsupported")

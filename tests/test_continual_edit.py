import unittest
from bioneuron_bench import continual_edit as c


class Edit(unittest.TestCase):
    def test_matching_and_withholding(self):
        a, b = [list(c.stream(7, 78, flag)) for flag in (False, True)]
        self.assertEqual(len(a), 168)
        seen = set()
        for (x, stage, y, label, old), other in zip(a, b):
            self.assertEqual((x, stage), other[:2])
            if stage == "revision":
                self.assertEqual(y, other[2])
                self.assertNotEqual(label, other[3])
            if x[1] and x[2]:
                self.assertNotIn(x, seen)
                self.assertIsNone(label)
                self.assertIsNone(other[3])
            seen.add(x)

    def test_constructive(self):
        for arm in c.ARMS:
            r = c.evaluate(lambda seed: c.Reference(arm), 39, 80, True)
            self.assertEqual(r["calls"], 39*24)
            if arm == "family":
                self.assertEqual(r["hits"]["far_edit"], 39)
                self.assertEqual(r["peak_payload"], 39*19)
            if arm == "frozen":
                self.assertEqual(r["old_intrusions"]["far_edit"], 39)
            if arm == "bounded":
                self.assertEqual(r["peak_payload"], 32*19)

    def test_prequential(self):
        calls = []
        class Probe:
            def predict(self, x):
                calls.append(x)
                return 0
            def learn(self, x, y):
                self_outer.assertEqual(calls[-1], x)
                calls.append(y)
            def payload_bytes(self):
                return 0
        self_outer = self
        c.evaluate(lambda seed: Probe(), 2, 90, True)
        expected = []
        for x, _, _, feedback, _ in c.stream(2, 90, True):
            expected.append(x)
            if feedback is not None:
                expected.append(feedback)
        self.assertEqual(calls, expected)

    def test_decline_and_invalid(self):
        def decline(seed):
            raise c.Unsupported()
        self.assertIsNone(c.evaluate(decline, 3, 81, False)["hits"])
        class Invalid(c.Reference):
            def predict(self, x):
                return True
        with self.assertRaises(ValueError):
            c.evaluate(lambda seed: Invalid("blind"), 2, 89, False)

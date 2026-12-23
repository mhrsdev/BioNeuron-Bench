import unittest

from bioneuron_bench.compute_budget import Budget


class TestBudget(unittest.TestCase):
    def test_failure(self):
        class Cancelled:
            def __getitem__(self, i):
                if i == 3:
                    raise InterruptedError()
                return 1

        ledger = Budget()
        with self.assertRaises(InterruptedError):
            ledger.predict(Cancelled(), 40, True)
        self.assertEqual((ledger.spent, ledger.limit), (3,4))
        self.assertEqual(ledger.predict([-1]*4,4), 0)
        self.assertEqual((ledger.spent, ledger.limit), (7,4))
        for v in (0, -1, 41, 1., True):
            with self.assertRaises(ValueError):
                ledger.predict([], v)
        self.assertEqual(ledger.spent, 7)

    def test_budget(self):
        ledger = Budget()
        self.assertEqual(ledger.predict([1]*4, 40, True), 1)
        self.assertEqual(ledger.spent, 4)
        self.assertEqual(ledger.predict([1,-1]*20, 40, True), 0)
        self.assertEqual((ledger.limit, ledger.spent), (4,44))

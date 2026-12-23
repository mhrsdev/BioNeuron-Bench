import unittest

import numpy as np

from bioneuron_bench.nec_constraints import (
    FIX, NAMES, construct, features, marginals, select_maps, solve, stats,
)


class ConstraintTests(unittest.TestCase):
    def test_fixture(self):
        # Identity requires all three attributes to match.
        answer = solve(np.array([[10, 10, 10]]))
        self.assertEqual(np.flatnonzero(answer).tolist(), [0, 21, 42, 63])
        for malformed in ([[10, 9, 11]], [[10, 10, 34]], [[10, 11]]):
            with self.assertRaises(ValueError):
                solve(np.array(malformed))

    def test_visible_only(self):
        wire = b'["cycle",[10,11,12]]'
        first, later = features(wire, 0), features(wire, 19)
        self.assertEqual(first[:3], ("cycle", 20, 3))
        self.assertEqual(first[:-2], later[:-2])
        self.assertEqual(len(NAMES), len(first))
        self.assertEqual(len(set(NAMES)), len(NAMES))

    def test_off_panel(self):
        rng = np.random.default_rng(887)
        fit, check = (select_maps(split, rng) for split in (0, 1))
        self.assertTrue(set(fit).isdisjoint(check))
        for ids in (fit, check):
            self.assertEqual([len(FIX[t]) for t in ids], [1]*4 + [0]*2 + [2]*2)
        rows, truth = construct(0)
        marginals(rows, 1)
        self.assertTrue(np.array_equal(solve(rows), truth))
        rows[0] = rows[1]
        with self.assertRaises(ValueError):
            marginals(rows, 1)

    def test_joint_pairs(self):
        labels = np.repeat([1, 0, 2], [2304, 1152, 1152])
        for answer in (labels != 1, labels == 0, labels != 0):
            score = stats(answer, labels, np.arange(len(labels)))
            self.assertEqual(score["paired"], score["unique"] *
                             (score["inconsistent"] + score["two"]) // 576)
            self.assertEqual(score["ba"], np.mean(answer == (labels != 1)))

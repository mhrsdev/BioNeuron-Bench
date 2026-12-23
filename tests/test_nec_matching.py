import unittest

import numpy as np

from bioneuron_bench.nec_matching import (
    NAMES, OBJECTS, block, decode, family, features, solve, stats, validate,
)


class Match(unittest.TestCase):
    example = b'["pick",[[0,1,2,3],[0,1,4,5],[0,2,4,6]]]'

    def test_solver(self):
        self.assertEqual(solve(self.example), (0,))
        self.assertEqual(solve(self.example.replace(b'0,2,4,6', b'2,3,4,5')), ())
        self.assertEqual(solve(self.example.replace(b'0,2,4,6', b'0,1,6,7')), (0, 1))
        with self.assertRaises(ValueError):
            solve(self.example.replace(b'0,1,2,3', b'0,1,2,2'))

    def test_family(self):
        rows = decode(self.example)
        key = family(rows)
        for i in range(3):
            altered = list(rows)
            altered[i] = tuple(x for x in OBJECTS if x not in rows[i])
            self.assertEqual(family(altered[::-1]), key)

    def test_exposure(self):
        a, b = features(self.example, 0), features(self.example, 29)
        self.assertEqual(len(a), len(NAMES))
        self.assertEqual(len(a), len(set(NAMES)))
        self.assertEqual(a[:12] + a[14:], b[:12] + b[14:])
        self.assertEqual(b[12:14], (29, 5))

    def test_fixture(self):
        cases = block(OBJECTS)
        with self.assertRaises(ValueError):
            validate(cases[:-1] + cases[:1])
        rng = np.random.default_rng(734)
        order = rng.permutation(len(cases))
        sizes = np.array([len(cases[i][1]) for i in order])
        for pred, pairs in ((sizes != 1, 576), (sizes == 0, 288), (sizes < 0, 0)):
            self.assertEqual(stats(pred, sizes, order.argsort())["correct_pairs"], pairs)

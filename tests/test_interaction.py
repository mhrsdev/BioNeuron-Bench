import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

from bioneuron_bench import interaction as m


class Interaction(unittest.TestCase):
    def test_sylvester_matches_explicit_pair_ridge(self):
        rng = np.random.default_rng(700)
        x = rng.normal(size=(4, 2))
        v = rng.normal(size=(6, 3))
        y = np.outer([1, -1]*2, [-1, 1]*3)
        c, err = m.solve(x @ x.T, v @ v.T, y)
        design = np.kron(x, v)
        explicit = np.linalg.solve(np.eye(6)+design.T @ design, design.T @ y.ravel())
        np.testing.assert_allclose((x.T @ c @ v).ravel(), explicit, atol=1e-10)
        self.assertLess(err, 1e-10)
        with self.assertRaises(ValueError):
            m.solve(x @ x.T, v @ v.T, np.ones_like(y))

    def test_mask_shapes(self):
        for shape in [(8, 16000), (8, 32, 32)]:
            ids = np.arange(1, np.prod(shape)+1).reshape(shape)
            masked = m.quarter(ids, 7)
            np.testing.assert_array_equal(masked, m.quarter(ids, 7))
            self.assertTrue(((masked == 0) | (masked == ids)).all())
            self.assertTrue(((masked != 0).reshape(8, -1).mean(1) == .25).all())

    def test_rectangle_and_rates(self):
        y = np.array([1, 1, 0, 0])
        sign = np.array([1, -1, -1, 1])
        p = np.outer(sign, sign) > 0
        self.assertEqual(m.rectangles(p), 0)
        p[-1, -1] = True
        p[-1, -2] = True
        self.assertEqual(m.rectangles(p), 1)
        bitmap = y[:, None, None].astype(float)
        a, v, predict, _ = m.fit(bitmap, y, bitmap, y)
        zero = np.zeros_like(bitmap)
        row, _ = m.counts(y, y, a(bitmap), v(1-bitmap), a(zero), v(zero), predict, 2)
        self.assertEqual(row["correct"]["early"], 0)
        self.assertEqual(row["correct"]["additive"], 8)
        row, _ = m.counts(y, y, a(1-bitmap), v(1-bitmap), a(zero), v(zero), predict, 2)
        self.assertEqual(row["both_wrong"], 16)
        self.assertEqual(row["correct"]["late"], 16)

    def test_bootstrap_both_axes(self):
        y = np.array([0, 0, 1, 1])
        rng = np.random.default_rng(707)
        u, v = m.weights(y, rng), m.weights(y, rng)
        vals = (np.arange(16).reshape(4, 4)/16)**2
        rng = np.random.default_rng(707)
        i, j = m.av.resample(y, rng), m.av.resample(y, rng)
        expected = vals[i[:, :, None], j[:, None, :]].mean((1, 2))
        np.testing.assert_allclose(((u @ vals)*v).sum(1), expected)

    def test_pin_before_reading_inputs(self):
        with TemporaryDirectory() as folder, patch.object(m.av, "inputs") as mocked:
            root = Path(folder)
            pin = root/"manifest.json"
            pin.write_bytes(b"{}")
            with self.assertRaises(ValueError):
                m.run(None, None, pin, root/"out.json")
            mocked.assert_not_called()

import unittest
from unittest.mock import patch

import numpy as np

from bioneuron_bench import resource_parity as r


class Parity(unittest.TestCase):
    def test_dense_reference(self):
        x, targets, _, matrix = r.inputs(88)
        for kind in r.READOUTS:
            m = r.Readout(matrix[:16], kind)
            self.assertEqual(m.budget(), (1280, 1808))
            s, w = np.zeros(16), np.zeros(16)
            for t, row in enumerate(x[:60]):
                u = np.array([sum(a*b for a, b in zip(values, row))
                              for values in matrix[:16]]) + .75*s
                s = np.where(u >= 1, 0., u)
                h = (u >= 1).astype(float) if kind == "spike" else np.clip(u, 0, 1)
                q = w @ h
                m.predict(row)
                self.assertAlmostEqual(m.last, q, places=11)
                np.testing.assert_allclose(m.state, s, atol=1e-12)
                y = int(targets["delayed"][t])
                m.learn(y)
                w += (y-q)*h/32
                np.testing.assert_allclose(m.weights, w, atol=1e-12)

    def test_prequential_and_zero(self):
        m = r.Readout(np.zeros((64, 8)), "clip")
        with self.assertRaises(ValueError):
            m.learn(1)
        self.assertEqual(m.predict(np.zeros(8)), 1)
        m.learn(-1)
        self.assertFalse(m.weights.any())
        with self.assertRaises(ValueError):
            m.learn(-1)

    def test_stream_gate(self):
        with patch.object(r, "WIDTHS", (16,)), patch.object(r, "TRAIN", 22), patch.object(r, "TEST", 6):
            report = r.world(77)
        rows = report["rows"]
        self.assertEqual(rows[0]["macs"], 16*(280+22))
        self.assertEqual(rows[0]["readout_writes"], 16*22)
        self.assertEqual(len({row["hidden"] for row in rows}), 1)
        for key in ("hidden", "macs", "resets", "updates", "array_bytes"):
            with self.assertRaises(ValueError):
                r.check([dict(rows[0], **{key: None}), *rows[1:]])

    def test_only_training_labels_can_change_predictions(self):
        with patch.object(r, "TRAIN", 25), patch.object(r, "TEST", 9):
            x, targets, _, weights = r.inputs(63)
            y = targets["current"]
            a = r.trial(x, y, y[:25], weights[:16], "spike")
            b = r.trial(x, -y, y[:25], weights[:16], "spike")
            self.assertEqual(a["replies"], b["replies"])
            self.assertEqual(a["hits"][1]+b["hits"][1], 9)

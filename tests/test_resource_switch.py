import unittest
from unittest.mock import patch

import numpy as np

from bioneuron_bench import resource_switch as module


class Probe:
    def declaration(self, h):
        return module.envelope(h)

    def drive(self, weights, features):
        return float(weights @ features)

    def update(self, weights, features, scratch, q, label):
        np.multiply(features, (.5/len(weights))*(label-q), out=scratch)
        weights += scratch


class Switch(unittest.TestCase):
    def test_order_and_freeze(self):
        events = []
        outer = self
        class Recorder(Probe):
            def drive(self, weights, features):
                outer.assertFalse(features.flags.writeable)
                outer.assertFalse(weights.flags.writeable)
                events.append("p")
                return super().drive(weights, features)
            def update(self, weights, features, scratch, q, label):
                outer.assertTrue(weights.flags.writeable)
                outer.assertFalse(features.flags.writeable)
                events.append(label)
                super().update(weights, features, scratch, q, label)
        x, a, b, m, _ = module.inputs(70)
        row = module.arm(lambda h: Recorder(), x, a, b, m[:64], "switch", "clip")
        expected = []
        for phase, targets in enumerate((a, b, a)):
            for j in range(640):
                expected.append("p")
                if j < 512:
                    expected.append(int(targets[640*phase+j]))
        self.assertEqual(events, expected)
        self.assertEqual(row["teaching_calls"], 1536)
        self.assertEqual(row["array_bytes"], 113*64)

    def test_shared_signals_and_prefix(self):
        with patch.object(module, "WIDTHS", (64,)):
            rows = module.world(lambda h: Probe(), 71)[0]["rows"]
        self.assertTrue(module.checked(rows))
        for key in ("hidden", "declared_writes", "prefix"):
            with self.assertRaises(ValueError):
                module.checked([dict(rows[0], **{key: None}), *rows[1:]])
        with self.assertRaises(ValueError):
            module.checked([None, *rows[1:]])

    def test_decline(self):
        def decline(h):
            raise module.Unsupported()
        missing = module.world(decline, 72)
        self.assertTrue(all(r["estimates"] is None for r in module.analyze([missing]*20)))

    def test_invalid_declarations_and_drive(self):
        x, a, b, m, _ = module.inputs(73)
        for method, value in (("declaration", dict(module.envelope(64), extra_bytes=False)),
                              ("drive", float("nan")), ("drive", 1), ("update", 0)):
            with patch.object(Probe, method, return_value=value), self.assertRaises(ValueError):
                module.arm(lambda h: Probe(), x, a, b, m[:64], "stable", "spike")

    def test_bin_indices(self):
        rows = []
        for schedule, kind in module.ARMS:
            bins = [[32]*7 for _ in range(30)]
            if schedule == "switch":
                bins[10][0], bins[17][0], bins[20][0] = 8, 28, 16
            rows.append(dict(schedule=schedule, kind=kind, bins=bins))
        with patch.object(module, "WIDTHS", (64,)):
            results = module.analyze([[dict(status="tested", rows=rows)]]*20)
        for row in results:
            self.assertEqual(row["estimates"]["primary"], [20/64]*3)
            self.assertEqual(row["estimates"]["return_gap"], [-.25]*3)

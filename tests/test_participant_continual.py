from argparse import Namespace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from bioneuron_bench import participant_continual as p
from bioneuron_bench import participant_summary as idx


class Abstain:
    def predict(self, x):
        return None
    def learn(self, x, label):
        pass
    def payload_bytes(self):
        return 0


class Continuous(unittest.TestCase):
    def test_partial_unsupported_abstain(self):
        _, counts = p.trial("CL2", 4, "info_change", 1, lambda *_: Abstain())
        for items, status in (([None]*2, "unsupported"), ([None, counts], "partial"),
                              ([counts]*2, "tested")):
            rows = list(p.collect("CL2", 4, "info_change", items))
            for row in idx.groups("cx8", rows):
                self.assertEqual(row["status"], status)
                self.assertIsNone(row["conditional"])
                if status == "tested":
                    self.assertEqual(row["abstained"], row["decisions"])
                    self.assertEqual(row["coverage"], 0)
                else:
                    self.assertIsNone(row["coverage"])
                    self.assertIsNone(row["abstained"])

    def test_trial_binding(self):
        args = ("CL1", 4, "change", 2)
        record, counts = p.trial(*args, lambda protocol, _: p.Admitted(protocol))
        self.assertEqual(p.trial(*args, None, record), (record, counts))
        for k, v in (("world", 2.0), ("world", False), ("tasks", 4.0),
                     ("peak_payload", True), ("calls", 96.0), ("updates", True),
                     ("tape", record["tape"][:-1]), ("visible", "unknown"),
                     ("tape", p.encode(bytes([8])*96)), ("tape", "!"*128)):
            with self.assertRaises(ValueError):
                p.trial(*args, None, dict(record, **{k: v}))

    def test_invalid_answer(self):
        with patch.object(Abstain, "predict", return_value=True):
            with self.assertRaises(ValueError):
                p.trial("CL1", 4, "change", 1, lambda *_: Abstain())

    def test_decline(self):
        def decline(*_):
            raise p.Unsupported()
        data = p.evaluate(decline, "x")
        self.assertEqual(len(data["ledger"]), 360)
        self.assertTrue(all(x["status"] == "unsupported" for x in data["rows"]))
        for records in (data["ledger"][:-1], data["ledger"][::-1]):
            with self.assertRaises(ValueError):
                p.evaluate(None, "x", records)

    def test_index_integration(self):
        with TemporaryDirectory() as tmp, patch.object(p, "SIZES", (4,)):
            root = Path(tmp)
            bundle = root/"bundle"
            bundle.mkdir()
            source = bundle/"cx8.py"
            source.write_bytes(b"raise RuntimeError()")
            (bundle/"model.py").write_bytes(source.read_bytes())
            out = bundle/"cx8"
            p.run(out, lambda protocol, seed: p.Admitted(protocol), source)
            plan = root/"plan.json"
            idx.pin(bundle, plan, "fixture", "v1")
            args = Namespace(bundle=bundle, plan=plan, av2=None, local=None,
                             action="build", out=root/"out")
            initial = idx.execute(args)
            args.action = "verify"
            self.assertEqual(idx.execute(args), initial)
            self.assertIn("conditional", (args.out/"cells.csv").read_text(encoding="utf-8"))
            source.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                p.verify(out, source)

from argparse import Namespace
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from bioneuron_bench import participant_summary as s


class Summary(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.bundle = self.root/"bundle"
        self.bundle.mkdir()
        self.plan = self.root/"pin.json"
        self.source = self.bundle/"cx5.py"
        self.model = self.bundle/"model.py"
        self.source.write_bytes(b"raise RuntimeError()")
        self.model.write_bytes(b"raise RuntimeError()")
        self.args = Namespace(bundle=self.bundle, plan=self.plan, out=self.root/"out",
                              av2=None, local=None, action="build")
        s.stream.run(self.bundle/"cx5", s.stream.Decline, s.stream.Decline, source=self.source)
        s.pin(self.bundle, self.plan, "DemoDeclined", "v1")

    def test_zero_credit_and_absence(self):
        data = s.replay(self.args)
        self.assertIsNone(data["score"])
        self.assertFalse(data["eligible"])
        self.assertEqual(sum(r["status"] == "absent" for r in data["rows"]), 3)
        self.assertEqual(sum(r["status"] == "unsupported" for r in data["rows"]), 48)
        self.assertTrue(all(r["correct"] is None for r in data["rows"]))

    def test_partial(self):
        row = dict(panel="TS2", track="sequence", level=4, status="tested", correct=2, n=3)
        values = list(s.groups("cx5", [row]*4+[dict(row, status="unsupported")]))
        self.assertEqual(values[0]["status"], "partial")
        self.assertEqual(values[0]["tested"], 4)
        self.assertIsNone(values[0]["decisions"])

    def test_inventory(self):
        with self.assertRaises(ValueError):
            s.bind(self.bundle, s.REFERENCE, s.VERSION)
        self.source.unlink()
        with self.assertRaises(ValueError):
            s.bind(self.bundle, "Example", "v1")
        self.model.unlink()
        with self.assertRaises(ValueError):
            s.bind(self.bundle, "=evil", "v1")
        (self.bundle/"cx7").mkdir()
        with self.assertRaises(ValueError):
            s.bind(self.bundle, s.REFERENCE, s.VERSION)

    def test_source_swap(self):
        for path in (self.source, self.model):
            path.write_bytes(b"other")
            with self.assertRaises(ValueError):
                s.replay(self.args)
            path.write_bytes(b"raise RuntimeError()")

    def test_repin_does_not_bypass_replay(self):
        (self.bundle/"cx5"/"index.html").write_bytes(b"changed")
        self.args.plan = self.root/"other.json"
        s.pin(self.bundle, self.args.plan, "DemoDeclined", "v1")
        with self.assertRaises(ValueError):
            s.execute(self.args)
        self.assertFalse(self.args.out.exists())

    def test_cli_roundtrip(self):
        command = [sys.executable, "-B", "-m", "bioneuron_bench.participant", "summary"]
        for action in ("build", "verify"):
            subprocess.run(command+[action, str(self.bundle), str(self.plan), str(self.args.out)],
                           capture_output=True, timeout=30, check=True)
        self.args.action = "verify"
        (self.args.out/"report.md").write_bytes(b"truncated")
        with self.assertRaises(ValueError):
            s.execute(self.args)

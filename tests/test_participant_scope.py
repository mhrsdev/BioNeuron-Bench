"""POS1. Declined and absent are separate even on a legacy CX7 index."""
from argparse import Namespace
import json
from pathlib import Path
import tempfile
import unittest

from audit import participant_scope as pos
from bioneuron_bench.api import Unsupported
from bioneuron_bench import participant_summary as cx


def decline(*args):
    raise Unsupported("off-panel decline")


class Scope(unittest.TestCase):
    def fixture(self, track):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        bundle = root / "bundle"
        bundle.mkdir()
        source = bundle / (track+".py")
        for p in (bundle / "model.py", source):
            p.write_bytes(b'raise RuntimeError("must never be imported")\n')
        if track == "cx5":
            cx.stream.run(bundle/track, decline, decline, source=source)
        else:
            cx.continual.run(bundle/track, decline, source)
        args = Namespace(bundle=bundle, plan=root/"plan.json", index=root/"summary",
                         action="build", av2=None, local=None)
        args.expect = cx.pin(bundle, args.plan, "Fixture", "test-1")
        args.out = args.index
        cx.execute(args)
        args.out = root/"report"
        return args

    def test_absent_cx8(self):
        args = self.fixture("cx5")
        original = json.loads((args.index / "results.json").read_bytes())
        self.assertFalse(any(r["track"] == "cx8" for r in original["rows"]))
        rows = pos.evaluate(args)
        groups = {r["track"]: r for r in rows["groups"] if r["panel"] == "all"}
        self.assertEqual(len(groups), 5)
        self.assertEqual(groups["cx8"]["status"], "absent")
        self.assertIsNone(groups["cx8"]["tested"])
        self.assertEqual(groups["cx5"]["status"], "unsupported")
        self.assertEqual(groups["cx5"]["unsupported"], 48)
        self.assertEqual(len(rows["rows"]), 444)
        self.assertEqual(sum(len(r["slots"]) for r in rows["rows"]), 2220)
        self.assertFalse(any(r["verified"] for r in rows["rows"]))
        self.assertIsNone(rows["score"])

    def test_verified_exports(self):
        args = self.fixture("cx8")
        expected = pos.execute(args)
        args.action = "verify"
        self.assertEqual(pos.execute(args), expected)
        data = json.loads((args.out / "scope.json").read_bytes())
        overall = [r for r in data["groups"] if r["track"] == "cx8" and r["panel"] == "all"]
        self.assertEqual(overall[0]["unsupported"], 180)
        for name in pos.NAMES:
            f = args.out / name
            raw = f.read_bytes()
            self.assertIn(b"unsupported", raw)
            f.write_bytes(raw.replace(b"unsupported", b"tested", 1))
            with self.assertRaises(ValueError):
                pos.execute(args)
            f.write_bytes(raw)
        other = args.index / "cells.csv"
        other.write_bytes(other.read_bytes()+b"extra")
        with self.assertRaises(ValueError):
            pos.execute(args)

    def test_boundary(self):
        args = self.fixture("cx8")
        pin = args.expect
        args.expect = "0"*64
        with self.assertRaises(ValueError):
            pos.evaluate(args)
        plan = cx.read_pin(args.plan)
        plan["scope"] = "0"*64
        args.expect = pos.digest(plan)
        args.plan.write_bytes(pos.canonical(plan)+b"\n")
        with self.assertRaisesRegex(ValueError, "scope"):
            pos.evaluate(args)
        plan["scope"] = pos.digest(pos.scope.locked())
        args.expect = pin
        args.plan.write_bytes(pos.canonical(plan)+b"\n")
        (args.bundle / "cx8.py").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            pos.evaluate(args)

    def test_mixed_abstention(self):
        args = self.fixture("cx8")
        rows = cx.replay(args)["rows"]
        cl = [r for r in rows if r["track"] == "cx8"]
        cl[0].update(tested=20, status="tested", decisions=10, correct=0,
                     answered=0, abstained=10, success=0., coverage=0., conditional=None)
        cl[1].update(tested=1, status="partial")
        summary = pos.native(rows, {"cx8"})
        total = next(x for x in summary if x["track"] == "cx8" and x["panel"] == "all")
        self.assertEqual((total["status"], total["tested"], total["partial"], total["unsupported"]),
                         ("mixed", 1, 1, 178))
        for field, invalid in (("conditional", 0.), ("answered", False), ("tested", 20.0)):
            prior = cl[0][field]
            cl[0][field] = invalid
            with self.assertRaises(ValueError):
                pos.native(rows, {"cx8"})
            cl[0][field] = prior

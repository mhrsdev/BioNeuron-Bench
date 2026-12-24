"""Stable score boundary and reference polarity."""
import unittest
from pathlib import Path
from bioneuron_bench import stable as app


class Stable(unittest.TestCase):
    @staticmethod
    def panel():
        path = Path(__file__).resolve().parents[1]/"docs/nec-bns-example/panel.json"
        return app.base.loads(path.read_bytes())

    def test_public_reference(self):
        data = app.package(app.d2.calculate(self.panel()))
        self.assertEqual(len(data["stages"]),5)
        self.assertEqual(data["maximum"],100000)
        self.assertEqual(len(data["categories"]),13)
        self.assertIsNone(data["provisional"])
        self.assertFalse(data["official"])
        self.assertTrue(all(x is None for x in data["domains"].values()))
        controls = data["controls"]
        self.assertGreater(controls["A"],0)
        self.assertEqual(controls["Z"],0)
        self.assertEqual(controls["R"],-1)
        self.assertEqual(controls["S"],controls["A"])
        reports = app.render(data)
        self.assertEqual(set(reports),app.REPORTS)
        self.assertIn(b"Unavailable",reports["index.html"])
        self.assertIn(b"<meter",reports["index.html"])

    def test_incomplete(self):
        panel = self.panel()
        panel["worlds"][0]["arms"][0]["stages"].pop()
        self.assertRaises(ValueError,app.package,app.d2.calculate(panel))

    def test_integrated_arithmetic(self):
        rows = {k:dict(worlds=[.8]*5) for k in app.base.PLAN}
        good = app.d2.combine(rows,[.8]*5)
        self.assertAlmostEqual(good["candidate"],80000)
        self.assertTrue(all(abs(d["per_1000"]-800)<1e-9 for d in good["domains"].values()))
        mixed = app.d2.combine(rows,[0.]*5)
        self.assertAlmostEqual(mixed["categories"]["grand"]["normalized"],.4)
        self.assertEqual(app.d2.combine(rows,[-1.]*5)["candidate"],0)

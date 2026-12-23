import json
from pathlib import Path
import unittest

from bioneuron_bench.evidence import calculate, example


class Arithmetic(unittest.TestCase):
    def test_calibration(self):
        path = Path(__file__).resolve().parents[1]/"docs"/"arithmetic.json"
        obj = json.loads(path.read_bytes())
        self.assertEqual(obj, example())
        result = calculate(obj)
        self.assertFalse(result["official"])
        self.assertEqual(result["arithmetic"],dict(cognitive=750,efficiency=500,
                                                  scalability=500,biological=1000))

    def test_missing(self):
        self.assertTrue(all(v is None for v in calculate({})["arithmetic"].values()))
        obj = example()
        obj["cognitive"]["organization_evidence"] = False
        obj["scalability"]["audited"] = False
        obj["efficiency"]["operations"] = None
        obj["biological"]["experimental"] = False
        self.assertTrue(all(v is None for v in calculate(obj)["arithmetic"].values()))
        obj = example()
        obj["efficiency"]["ready_ms"] = float("nan")
        self.assertRaises(ValueError,calculate,obj)

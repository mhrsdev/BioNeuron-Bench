import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from bioneuron_bench.extreme_arithmetic import export_arithmetic
from bioneuron_bench.extreme_bns import calculate
from test_extreme_core import fixture


class Formats(unittest.TestCase):
    def test_export(self):
        scope,rows,review = fixture()
        result = calculate(scope,rows,review)
        self.assertEqual(result["per_1000"]["efficiency"],500)
        self.assertAlmostEqual(result["candidate_interval"][0],result["candidate"])
        with TemporaryDirectory() as root:
            folder = Path(root)/"out"
            export_arithmetic(result,folder)
            self.assertEqual(json.loads((folder/"arithmetic.json").read_bytes()),result)
            with (folder/"levels.csv").open() as source:
                cells = list(csv.DictReader(source))
                self.assertEqual(len(cells),264)
                self.assertEqual({float(row["candidate"]) for row in cells},{result["candidate"]})
            for name in ["README.md","index.html"]:
                text = (folder/name).read_text("utf8")
                self.assertIn(f"{result['candidate']:.6f}",text)
                self.assertIn("No official score",text)
        v = next(iter(review.values()))
        v["value"] = True
        self.assertEqual(calculate(scope,rows,review)["status"],"invalid")

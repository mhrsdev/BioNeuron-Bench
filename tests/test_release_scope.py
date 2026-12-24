from copy import deepcopy
import csv
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from bioneuron_bench import release_scope as sc


class Scope(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lock = sc.locked(Path(__file__).resolve().parents[1])
        cls.report = sc.build(cls.lock)

    def test_endpoints(self):
        rows = self.report["rows"]
        keys = [(r["category"],r["test"],r["level"]) for r in rows]
        self.assertEqual(len(keys),444)
        self.assertEqual(len(set(keys)),444)
        self.assertEqual(set(self.report["domains"]),set(sc.base.DOMAINS))
        self.assertEqual(len({key[0] for key in keys}),13)
        self.assertEqual(self.report["verified_replicate_rows"],0)
        self.assertTrue(all(row["arithmetic"]=="implemented" and
                            row["full_endpoint"]=="unsupported" and
                            not row["verified_replicates"] and
                            row["required_replicates"]==list(range(5)) for row in rows))
        self.assertEqual(self.report["supplementary"]["stages"],5)
        self.assertFalse(self.report["official"])
        self.assertNotIn("score",self.report)

    def test_limits(self):
        lookup = {(r["test"],r["level"]):r for r in self.report["rows"]}
        for test in ("voltage","events"):
            self.assertEqual(lookup[test,12]["relation"],"stopped")
        self.assertEqual(lookup["spines",2]["relation"],"synthetic")
        for level in range(1,13):
            self.assertEqual(lookup["temporal",level]["relation"],"level")
            self.assertEqual(lookup["temporal",level]["receipt_refs"],["TS2","TS1"])
            self.assertNotIn(("sequence",level),lookup)
            self.assertEqual(lookup["waveform",level]["relation"],"component")
            self.assertIn("AV2",lookup["joint",level]["receipt_refs"])
            c = lookup["causal",level]
            self.assertEqual(c["relation"],"level")
            self.assertEqual(c["receipt_refs"],["CR1"])
            self.assertEqual(c["full_endpoint"],"unsupported")
            h = lookup["horizon",level]
            self.assertEqual(h["relation"],"level")
            self.assertEqual(h["receipt_refs"],["HR1","HR2"])
            self.assertEqual(h["required"]["size"],100*2**((level+1)//2))
            self.assertEqual(h["full_endpoint"],"unsupported")
        self.assertEqual(lookup["width",1]["relation"],"component")
        self.assertEqual(lookup["width",3]["relation"],"load")
        self.assertEqual(lookup["persistence",12]["required"]["facts"],1000000)
        self.assertEqual(lookup["immediate",7]["required"]["tasks"],1000)
        self.assertEqual(lookup["waveform",5]["required"]["count"],6000)
        self.assertTrue(all(r["relation"] in sc.LEGEND for r in lookup.values()))

    def test_export_roundtrip(self):
        with TemporaryDirectory() as tmp:
            where = Path(tmp).resolve()/"scope"
            sc.export(self.report,where)
            sc.verify(self.report,where)
            data = (where/"matrix.csv").read_text(encoding="utf8")
            self.assertEqual(len(list(csv.DictReader(StringIO(data)))),444)
            with self.assertRaises(ValueError):
                sc.export(self.report,where)
            for name in sc.ARTIFACTS:
                path = where/name
                raw = path.read_bytes()
                path.write_bytes(raw+b" ")
                with self.assertRaises(ValueError):
                    sc.verify(self.report,where)
                path.write_bytes(raw)
            (where/"extra.txt").write_text("drift")
            with self.assertRaises(ValueError):
                sc.verify(self.report,where)

    def test_source_or_receipt_drift(self):
        changed = deepcopy(self.lock)
        changed["receipts"]["GI1"] = "0"*64
        with patch.object(sc,"snapshot",return_value=changed),self.assertRaises(ValueError):
            sc.locked(".")
        with patch.object(sc,"package_sources",return_value={}),self.assertRaises(ValueError):
            sc.locked()
        changed["reference_sha256"] = "0"*64
        with self.assertRaises(ValueError):
            sc.build(changed)
        self.assertEqual(sc.hash_text(b"a\r\n"),sc.hash_text(b"a\n"))

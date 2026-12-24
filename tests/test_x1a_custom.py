"""XC1. Adverse fixtures exercise the data verifier with trusted local control outputs."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from audit import custom_x1a as xc
from bioneuron_bench.extreme import run


class Constant:
    def reset(self, seed, width, classes):
        pass

    def predict(self, x):
        return 0


class Custom(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        scratch = tempfile.TemporaryDirectory()
        cls.addClassCleanup(scratch.cleanup)
        cls.root = Path(scratch.name) / "fixture"
        run(models={"unknown": Constant}, tracks=("composition",), feedback="none", out=cls.root)
        cls.orig = {f.name: f.read_bytes() for f in cls.root.iterdir()}
        cls.ref = [list(xc.reference(w, "composition", "none")) for w in range(5)]

    def setUp(self):
        for name, data in self.orig.items():
            (self.root / name).write_bytes(data)
        self.d = json.loads(self.orig["report.json"])

    def verify(self):
        # Limit negative fixtures to one shared independently reconstructed schedule.
        with patch.object(xc, "reference", side_effect=lambda w, t, f: iter(self.ref[w])):
            return xc.verify(self.root, ["unknown"], ["composition"], "none")

    def replace(self, name, content):
        (self.root / name).write_bytes(content)
        self.d["files"][name] = sha256(content).hexdigest()
        (self.root / "report.json").write_text(json.dumps(self.d), encoding="utf8")

    def test_ok(self):
        got = self.verify()
        self.assertFalse(got["eligible"])
        self.assertEqual(got["scored"], 5760)
        self.assertEqual(got["prediction_digests_checked"], 60)
        self.assertIsNone(got["bns"])

    def test_bad_events(self):
        first, second, rest = self.orig["events.jsonl"].split(b"\n", 2)
        e = json.loads(first)
        for field, value in (("label", float(e["label"])), ("prediction", False),
                             ("prediction", 1), ("tick", False), ("score", 1), ("release", 1)):
            with self.subTest(field=field, value=value):
                raw = json.dumps(dict(e, **{field: value})).encode()
                self.replace("events.jsonl", raw+b"\n"+second+b"\n"+rest)
                with self.assertRaises(ValueError):
                    self.verify()
        for raw in (second+b"\n"+first+b"\n"+rest, first+b"\n",
                    first[:-1]+b',"prediction":0}\n'+second+b"\n"+rest,
                    self.orig["events.jsonl"]+b"\n"):
            self.replace("events.jsonl", raw)
            with self.assertRaises(ValueError):
                self.verify()

    def test_bad_metrics(self):
        for field, value in (("accuracy", False), ("world", 0.0), ("curve", [0.0]),
                             ("predictions_sha256", "0"*64), ("updates", 1), ("cpu_s", float("inf"))):
            data = json.loads(self.orig["report.json"])
            data["rows"][0][field] = value
            (self.root / "report.json").write_text(json.dumps(data), encoding="utf8")
            with self.assertRaises(ValueError):
                self.verify()
        self.d["summary"]["unknown"]["high"] = 2.0
        (self.root / "report.json").write_text(json.dumps(self.d), encoding="utf8")
        with self.assertRaises(ValueError):
            self.verify()

    def test_display_even_after_rehash(self):
        for name in ("REPORT.md", "summary.csv", "index.html"):
            self.d = json.loads(self.orig["report.json"])
            self.replace(name, self.orig[name]+b"altered")
            with self.assertRaisesRegex(ValueError, "display"):
                self.verify()
            (self.root / name).write_bytes(self.orig[name])

    def test_inventory(self):
        with self.assertRaises(ValueError):
            xc.verify(self.root, ["other"], ["composition"], "none")
        (self.root / "unrequested.py").write_bytes(b"")
        with self.assertRaises(ValueError):
            self.verify()
        (self.root / "unrequested.py").unlink()

    def test_unscored_hash_is_unavailable(self):
        # Only the digest format can be checked when writes are absent.
        ref = next(xc.reference(0, "memory", "none"))
        key = dict(world=0, model="custom", level=1, track="memory")
        from bioneuron_bench.extreme import trial
        from collections import defaultdict
        from io import StringIO
        log = StringIO()
        row = trial(Constant(), "custom", 0, "memory", 1, "none", 0, ref[1], defaultdict(list), log)
        row = json.loads(json.dumps(row, allow_nan=False))
        row["predictions_sha256"] = "0"*64
        got = xc.cell(row, key, ref, BytesIO(log.getvalue().encode()))
        self.assertEqual((got["events"], got["scored"]), (21, 10))

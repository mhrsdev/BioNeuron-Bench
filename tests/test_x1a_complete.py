"""XC2. Short, off-panel Grand fixture for delayed crossing and write tamper tests."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from audit import capture_x1a as cap
from audit import complete_x1a as read
from audit import extreme_replay
from bioneuron_bench import extreme_world as world


class Cycle:
    def reset(self, seed, width, classes):
        self.next = 0

    def predict(self, x):
        result = self.next
        self.next = (self.next+1) % 4
        return result

    def learn(self, tick, x, label):
        x[:] = 0  # The observer must bind the original values before this permissible mutation.


class Broken(Cycle):
    def predict(self, x):
        return True


class Sidecar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        for obj in (world, extreme_replay):
            guard = patch.object(obj, "GAPS", [10]*12)
            guard.start()
            cls.addClassCleanup(guard.stop)
        cls.folder = Path(tmp.name) / "sample"
        cls.pin = cap.capture(models={"cycle": Cycle}, out=cls.folder, tracks=["grand"], feedback="full")
        cls.binfile = cls.folder / "predictions.bin"
        cls.manifest = cls.folder / "capture.json"
        cls.first = cls.binfile.read_bytes()
        cls.original = cls.manifest.read_bytes()

    def setUp(self):
        self.binfile.write_bytes(self.first)
        self.manifest.write_bytes(self.original)

    def verify(self, pin=None):
        return read.verify(self.folder, ["cycle"], ["grand"], "full", pin or self.pin)

    def repin(self, **change):
        data = json.loads(self.original)
        data.update(change)
        blob = read.canonical(data) + b"\n"
        self.manifest.write_bytes(blob)
        return sha256(blob).hexdigest()

    def test_complete(self):
        report = self.verify()
        self.assertEqual(report["prediction_digests_checked"], 60)
        self.assertEqual(report["unscored"], 60*11)
        self.assertEqual(report["scored"], 60*106)
        self.assertEqual(report["schedule"], {"updates": 5*(96*12-5), "resets": 5, "predictions": 60*117})
        self.assertFalse(report["eligible"])
        self.assertIsNone(report["bns"])

    def test_changed_stream(self):
        raw = self.first
        # 48 direct positions, 11 writes, then 10 scored recalls.
        for i, msg in ((1, "scored mismatch"), (48, "cell digest"), (49, "invalid class")):
            with self.subTest(position=i):
                bad = bytearray(raw)
                bad[i] = 9 if i == 49 else (bad[i]+1) % 4
                self.binfile.write_bytes(bad)
                new = self.repin(predictions_sha256=sha256(bad).hexdigest())
                with self.assertRaisesRegex(ValueError, msg):
                    self.verify(new)

    def test_reordered_inserted_missing(self):
        raw = self.first
        for bad in (raw[:48]+raw[48:50][::-1]+raw[50:], raw[:-1], raw+b"x"):
            self.binfile.write_bytes(bad)
            with self.assertRaises(ValueError):
                self.verify(self.repin(predictions_sha256=sha256(bad).hexdigest()))

    def test_pin_and_manifest(self):
        with self.assertRaisesRegex(ValueError, "pin"):
            self.verify("0"*64)
        for change in (dict(chronology_sha256="0"*64), dict(eligible=0), dict(extra=True)):
            with self.assertRaisesRegex(ValueError, "manifest mismatch"):
                self.verify(self.repin(**change))

    def test_interruption(self):
        with tempfile.TemporaryDirectory() as base:
            dest = Path(base) / "packet"
            with self.assertRaises(ValueError):
                cap.capture(models={"broken": Broken}, out=dest, tracks=["grand"], feedback="full")
            self.assertFalse((dest / "capture.json").exists())
            with self.assertRaises(ValueError):
                read.verify(dest, ["broken"], ["grand"], "full", self.pin)

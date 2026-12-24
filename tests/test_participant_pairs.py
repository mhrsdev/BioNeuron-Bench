from argparse import Namespace
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from bioneuron_bench import participant_pairs as p


def local_case(root):
    items = []
    for i in range(8):
        payload = bytes([i+1, 0]) if i < 4 else bytes(i)+b"\x01"+bytes(1023-i)
        pin = sha256(payload).hexdigest()
        (root/(pin+".bin")).write_bytes(payload)
        items.append(dict(channel=p.CHANNELS[i//4], label=i%2, split=("train", "dev")[i//2%2],
                          sha256=pin, group=pin))
    data = dict(version="CX6-local", permitted=True, items=items, provenance={
        c: dict(source="index fixture", license="test-only") for c in p.CHANNELS})
    (root/"manifest.json").write_bytes(p.canonical(data))
    return data


class Pairs(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.data = local_case(self.root)
        self.args = Namespace(path=self.root/"result", local=self.root, source=None)

    def reject(self):
        (self.root/"manifest.json").write_bytes(p.canonical(self.data))
        with self.assertRaises(ValueError):
            p.local(self.root)

    def test_manifest_integrity_and_permissions(self):
        self.data["permitted"] = 1
        self.reject()
        self.data["permitted"] = True
        self.data["items"][0]["sha256"] = "../unauthorized"
        self.reject()
        self.data = local_case(self.root)
        item = self.data["items"][0]
        (self.root/(item["sha256"]+".bin")).write_bytes(b"x")
        self.reject()

    def test_group_and_content_overlap(self):
        self.data["items"][0]["group"] = self.data["items"][2]["group"]
        self.reject()
        self.data = local_case(self.root)
        padded = b"\x01\x00\x00\x00"
        pin = sha256(padded).hexdigest()
        (self.root/(pin+".bin")).write_bytes(padded)
        self.data["items"][2]["sha256"] = pin
        self.reject()

    def test_cli_and_verification(self):
        command = [sys.executable, "-B", "-m", "bioneuron_bench.participant", "pairs"]
        for action in ("demo", "verify"):
            subprocess.run(command+[action, str(self.args.path), "--local", str(self.root)],
                           check=True, timeout=15, capture_output=True)
        self.assertEqual(set(p.NAMES), {f.name for f in self.args.path.iterdir()})
        data = p.loads((self.args.path/"results.json").read_bytes())
        self.assertEqual(len(data["rows"]), 24)
        self.assertTrue(all(r["correct"] == 2 for r in data["rows"] if r["mask"] != "joint"))
        for file in self.args.path.iterdir():
            self.assertNotIn(b"index fixture", file.read_bytes())
        (self.args.path/"cells.csv").write_bytes(b"truncated")
        with self.assertRaises(ValueError):
            p.verify(self.args)

    def test_decline_without_import(self):
        def decline():
            raise p.Unsupported()
        self.args.source = self.root/"unexecuted.py"
        self.args.source.write_bytes(b"raise Exception()")
        value = p.run(self.args, decline, self.args.source)
        with patch.object(p, "trial", side_effect=AssertionError()):
            self.assertEqual(p.verify(self.args), value)
        data = p.loads((self.args.path/"results.json").read_bytes())
        self.assertTrue(all(r["signed"] is None and r["calls"] == 0 for r in data["rows"]))
        self.args.source.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            p.verify(self.args)

    def test_inconsistent_omission_fails(self):
        class Alternating:
            def __init__(self):
                self.votes = iter([0, 0, 0, 1])
            def predict(self, x, v):
                assert not (x.flags.writeable or v.flags.writeable)
                return next(self.votes)
        rows, _ = p.local(self.root)
        (_, _, x, y), (_, _, v, z) = p.av.materialize(rows, 50, "raw")
        with self.assertRaises(ValueError):
            p.assess(Alternating(), x, v, y[:, None] == z[None, :], "zero_image")

    def test_no_bad_timing_or_count(self):
        source, _ = p.local(self.root)
        prepared = p.av.materialize(source, 50, "raw")
        truth = prepared[0][-1][:, None] == prepared[1][-1][None, :]
        row = p.trial(p.Nearest, prepared, truth)["masks"]["joint"]
        for key, bad in (("p50_ns", True), ("calls", 1), ("matrix", [[2, 0], [2, 1]])):
            with self.assertRaises(ValueError):
                p.validate(dict(row, **{key: bad}), truth)

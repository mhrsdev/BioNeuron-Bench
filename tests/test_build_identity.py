"""Synthetic BI1 inventory fixtures, no module imports from the fake installation."""
import base64
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from audit import build_identity as bi


class Identity(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.package = self.root / bi.PACKAGE
        self.meta = self.root / (bi.PACKAGE+"-1.0.0rc1+example.dist-info")
        (self.package / "schemas").mkdir(parents=True)
        self.meta.mkdir()
        (self.meta/"METADATA").write_bytes(b"Name: bioneuron-bench\nVersion: 1.0.0rc1+example\n\n")
        (self.meta/"WHEEL").write_bytes(b"Root-Is-Purelib: true\n")
        (self.meta/"entry_points.txt").write_bytes(b"[console_scripts]\n")
        self.source = self.package/"__init__.py"
        self.source.write_bytes(b"raise RuntimeError('never import')\n")
        (self.package/"release_scope.py").write_bytes(b"# test\n")
        sources = {p.name: bi.audit.sha(p.read_bytes()) for p in self.package.glob("*.py")}
        self.lock = self.package/bi.audit.LOCK
        self.lock.write_bytes(bi.audit.canonical(dict(package=sources, version="SC1")) + b"\n")
        self.refresh()

    def refresh(self):
        lines = []
        for p in self.root.rglob("*"):
            if not p.is_file() or p.name=="RECORD":
                continue
            data = p.read_bytes()
            sha = base64.urlsafe_b64encode(bi.hashlib.sha256(data).digest()).rstrip(b"=").decode()
            lines.append(f"{p.relative_to(self.root).as_posix()},sha256={sha},{len(data)}\n")
        (self.meta/"RECORD").write_bytes("".join(lines).encode())

    def test_repeat_pin_and_scope(self):
        first = bi.identify(self.root)
        self.assertEqual(first, bi.identify(self.root))
        self.assertFalse(first["eligible"])
        self.assertEqual(bi.identify(self.root, self.root, first["build_sha256"],
                                     first["scope_sha256"])["status"], "matched")
        for key in ("expect", "expect_scope"):
            with self.assertRaises(ValueError):
                bi.identify(self.root, **{key: "0"*64})

    def test_byte_difference_same_scope(self):
        first = bi.identify(self.root)
        self.source.write_bytes(self.source.read_bytes().replace(b"\n", b"\r\n"))
        with self.assertRaisesRegex(ValueError, "RECORD"):
            bi.identify(self.root)
        self.refresh()
        second = bi.identify(self.root)
        self.assertEqual(first["scope_sha256"], second["scope_sha256"])
        self.assertNotEqual(first["build_sha256"], second["build_sha256"])

    def test_scope_integrity(self):
        self.source.write_bytes(b"# other evaluator\n")
        self.refresh()
        with self.assertRaisesRegex(ValueError, "SC1"):
            bi.identify(self.root)

    def test_metadata_and_missing_members(self):
        before = bi.identify(self.root)
        changed = self.meta / "WHEEL"
        changed.write_bytes(b"Generator: another backend\n")
        with self.assertRaisesRegex(ValueError, "RECORD"):
            bi.identify(self.root)
        self.refresh()
        with self.assertRaisesRegex(ValueError, "build mismatch"):
            bi.identify(self.root, expect=before["build_sha256"])
        self.lock.unlink()
        with self.assertRaises(ValueError):
            bi.identify(self.root)

    def test_duplicate_and_ambiguous(self):
        record = self.meta/"RECORD"
        record.write_bytes(record.read_bytes()*2)
        with self.assertRaisesRegex(ValueError, "record layout"):
            bi.identify(self.root)
        self.refresh()
        (self.root/"bioneuron_bench-2.0.dist-info").mkdir()
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            bi.identify(self.root)

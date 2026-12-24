"""No wheel imports or submitted code execution. Synthetic preflight records only."""
from io import BytesIO
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from audit import participant_recovery as p
from audit import participant_scope as pos


def archive(files):
    buf = BytesIO()
    with ZipFile(buf, "w") as z:
        for key, content in files.items():
            z.writestr("bioneuron_bench/" + key, content)
    return buf.getvalue()


class Offline(unittest.TestCase):
    def setUp(self):
        self.files = {name: b"raise RuntimeError('never import this fixture')\n"
                      for name in ["__init__.py", "participant_summary.py", "release_scope.py"]}
        lock = dict(version="SC1", package={k: p.sha(v) for k,v in self.files.items()})
        self.files[p.LOCK] = p.canonical(lock) + b"\n"
        self.plan = dict(format="CX7-v1", model="demo", version="v1", tracks={"cx2": {}},
                         scope=p.sha(p.canonical(lock)), common_source=None, mode="declared",
                         eligible=False, official=False)

    def test_old_scope_decline(self):
        # CX7 had no continual attribute. Unsupported streaming rows must still be checkable.
        old = SimpleNamespace(entry=pos.index.entry)
        rows = [old.entry(k, "-", "-", None, None, None) for k in ("cx2", "cx4", "cx6")]
        rows.extend(old.entry("cx5", protocol, "fixture", i, 0, 5)
                    for protocol in ("AS1", "TS2") for i in range(24))
        with patch.object(pos, "index", old):
            groups = pos.native(rows, {"cx5"})
        self.assertEqual(next(g["status"] for g in groups if g["track"] == "cx8"), "absent")
        self.assertEqual(next(g["unsupported"] for g in groups if g["track"] == "cx5"), 48)

    def test_pins(self):
        raw = archive(self.files)
        with tempfile.TemporaryDirectory() as root:
            plan = Path(root)/"plan.json"
            wheel = Path(root)/"local.whl"
            wheel.write_bytes(raw)
            body = p.canonical(self.plan)
            plan.write_bytes(body+b"\n")
            ok = p.preflight(plan,p.sha(body),wheel,p.sha(raw))
            self.assertFalse(ok["evidence_verified"])
            for pin, wh in ((p.sha(body+b"\n"),p.sha(raw)), (p.sha(body),"0"*64)):
                with self.assertRaises(ValueError):
                    p.preflight(plan,pin,wheel,wh)
            for field in (dict(scope="0"*64), dict(official=0), dict(tracks={"cx8": {}})):
                body = p.canonical(dict(self.plan, **field))
                plan.write_bytes(body+b"\n")
                with self.assertRaises(ValueError):
                    p.preflight(plan,p.sha(body),wheel,p.sha(raw))

    def test_installed(self):
        with tempfile.TemporaryDirectory() as root:
            dest = Path(root)
            (dest/"schemas").mkdir()
            for k,v in self.files.items():
                (dest/k).write_bytes(v)
            p.installed(dest,self.files)
            (dest/"__init__.py").write_bytes(b"changed")
            with self.assertRaises(ValueError):
                p.installed(dest,self.files)

    def test_altered_members(self):
        for key in ("__init__.py", "__INIT__.py", "../extra.py", "shadow.py"):
            raw = archive({**self.files, key: b"changed"})
            with self.assertRaises(ValueError):
                p.payload(raw,p.sha(raw))
        with self.assertRaises(ValueError):
            p.mapping(b'{"x":0,"x":0}\n')

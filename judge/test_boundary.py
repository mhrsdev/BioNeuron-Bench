import io
import hashlib
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import control as c
import reference
from score import canonical, digest


class Boundary(unittest.TestCase):
    def test_blind(self):
        rows=c.decode(c.fixture())
        expected=[y for x,y in rows]
        answers=[c.choice(reference.answer(c.message(x))) for x,_ in rows]
        for x,_ in rows:
            self.assertEqual(c.message(x),canonical({"x":x}))
        out=c.measure(expected,[32,digest(expected)],answers,[32,digest(answers)])
        self.assertEqual(out["matrix"],[[14,2],[2,14]])
        self.assertEqual(out["balanced_accuracy"],.875)
        self.assertFalse(out["official"])

    def test_separate_scoring(self):
        v=[1,0]*8
        k=[16,digest(v)]
        for a,b in [(v,v[:-1]),(v[::-1],v),(v,v[::-1]),(v,[0]*16)]:
            with self.assertRaises(ValueError):
                c.measure(a,k,b,k)
        for a in [[0]*16,[False]*16,[1.0]*16,list(range(16))]:
            with self.assertRaises(ValueError):
                c.measure(a,[16,digest(a)],v,k)

    def test_fields(self):
        good=canonical({"prediction":1})
        for v in [True,1.0,-1,2,None,"0",{},[0]]:
            with self.assertRaises(ValueError):
                c.choice(canonical({"prediction":v}))
        for b in [good[:-1],good+good,b'{"prediction":0,"prediction":1}\n',
                  canonical({"prediction":1,"score":1}),good+b" ",b"0"*65536]:
            with self.assertRaises(ValueError):
                c.choice(b)
        for k in ["seed","phase","target","metadata","y","id"]:
            with self.assertRaises(ValueError):
                reference.answer(canonical({"x":[1]*8,k:0}))

    def test_data(self):
        for b in [b"",c.fixture()*2,c.fixture()+b"\n",
                  c.fixture()+canonical({"x":[0]*7,"y":1}),
                  c.fixture()+canonical({"x":[False]*8,"y":0})]:
            with self.assertRaises(ValueError):
                c.decode(b)

    def test_control(self):
        secret=b"e"*64+b"\n"
        self.assertEqual(c.seed(io.BytesIO(secret)),int(secret,16))
        for raw in (b"",secret[:-1],secret*2):
            with self.assertRaises(ValueError):
                c.seed(io.BytesIO(raw))
        with self.assertRaises(ValueError):
            c.command("latest","fixture")
        cmd=c.command("sha256:"+"0"*64,"j1-"+"0"*24)
        self.assertTrue({"--network=none","--read-only","--cap-drop=ALL","--pull=never"}<=set(cmd))

    @unittest.skipUnless(sys.platform=="linux","Linux descriptors")
    def test_private_reader(self):
        pin=hashlib.sha256(c.fixture()).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            path=d/"panel.jsonl"
            path.write_bytes(c.fixture())
            fd=os.open(d,os.O_RDONLY|os.O_DIRECTORY)
            try:
                for mode in (0o644,0o600):
                    path.chmod(mode)
                    d.chmod(0o500)
                    with self.assertRaises(ValueError):
                        c.source(fd,pin)
                path.chmod(0o400)
                with self.assertRaises(ValueError):
                    c.source(fd,"0"*64)
                self.assertEqual(len(c.source(fd,pin)),32)
                d.chmod(0o700)
                with self.assertRaises(ValueError):
                    c.source(fd,pin)
                alias=d/"other"
                path.rename(alias)
                path.symlink_to(alias)
                d.chmod(0o500)
                with self.assertRaises(OSError):
                    c.source(fd,pin)
                d.chmod(0o700)
                path.unlink()
                os.link(alias,path)
                d.chmod(0o500)
                with self.assertRaises(ValueError):
                    c.source(fd,pin)
            finally:
                os.close(fd)
                d.chmod(0o700)

    @unittest.skipUnless(sys.platform=="linux","Linux pipes")
    def test_pipe(self):
        r,w=os.pipe()
        with os.fdopen(r,"rb") as rd,os.fdopen(w,"wb") as wr:
            with self.assertRaises(TimeoutError):
                c.read_answer(rd,time.monotonic()+.01)
            wr.write(b"1"*64)
            wr.flush()
            with self.assertRaises(ValueError):
                c.read_answer(rd,time.monotonic()+1)


if __name__=="__main__":
    unittest.main()

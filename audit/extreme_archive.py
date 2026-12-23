"""Reconstitute only the fixed development receipts, then verify every decision."""
import gzip
import hashlib
import json
from pathlib import Path
import tempfile

from audit.extreme_replay import verify

ROOT = Path(__file__).resolve().parents[1]/"docs"/"extreme-demo"
FILES = {"report.json","summary.csv","REPORT.md","events.jsonl","index.html"}


def check(path):
    source = ROOT/path
    hashes = json.loads((source/"raw-hashes.json").read_bytes())
    if set(hashes)!=FILES:
        raise ValueError("file inventory")
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp)
        for name in FILES:
            if name=="events.jsonl":
                with gzip.open(source/(name+".gz"),"rb") as f:
                    data = f.read(30_000_001)
            else:
                data = (source/name).read_bytes()
            if len(data)>30_000_000 or hashlib.sha256(data).hexdigest()!=hashes[name]:
                raise ValueError(name)
            (dest/name).write_bytes(data)
        if path=="frontier":
            verify(dest,"random linear lif adaptive_lif mlp recurrent associative local_snn biophysical".split(),
                   ["composition","adaptation"])
        else:
            verify(dest,["blind","structured"],["composition","memory","adaptation","grand"],
                   "partial" if path=="core" else path)


if __name__=="__main__":
    for name in ("core","full","none","frontier"):
        check(name)

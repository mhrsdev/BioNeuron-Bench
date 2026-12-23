"""R2 | Separate draft arithmetic diagnostic for the original public CSV."""
import argparse
import csv
from hashlib import sha256
import io
import json
from math import isclose
from pathlib import Path

import numpy as np

from .baselines import REGISTRY
from .tasks import AXES, MECHANISMS
from .signed_metrics import whole_world

PIN = "5a872404c18ee450e167b954b520ea782558a220ddcb47c25804155fa2a765c8"


def parse(blob):
    if sha256(blob).hexdigest()!=PIN:
        raise ValueError("expected exact published LF bytes")
    rows = list(csv.DictReader(io.StringIO(blob.decode("utf8"))))
    expected = [(m,a,l,i,w) for m in REGISTRY for a in AXES for l in range(1,8)
                for i in range(5) for w in ((16,64,256) if a=="scalability" else (16,))]
    if len(rows)!=len(expected):
        raise ValueError("incomplete schedule")
    for row,key in zip(rows,expected):
        m,a,l,i,w = key
        fields = ("model","axis","level","index","width")
        if tuple(row[k] for k in fields)!=tuple(map(str,key)):
            raise ValueError("unexpected order or cell key")
        if a in MECHANISMS:
            if row["status"]!="unsupported" or any(row[k] for k in (
                    "accuracy","balanced_accuracy","normalized","predictions_sha256")):
                raise ValueError("invalid mechanism evidence")
            continue
        if row["status"]!="tested" or len(bytes.fromhex(row["predictions_sha256"]))!=32:
            raise ValueError("missing prediction receipt")
        b = float(row["balanced_accuracy"])
        if (not 0<=b<=1 or not 0<=float(row["accuracy"])<=1
                or not isclose(float(row["normalized"]),max(0,2*b-1),rel_tol=0,abs_tol=1e-14)):
            raise ValueError("invalid score")
        if a in AXES[:19]:
            yield m,i,b


def aggregate(values):
    b = np.asarray(values,dtype=float)
    if b.ndim!=2 or b.shape[1]<1 or not np.all((0<=b)&(b<=1)):
        raise ValueError("expected a populated accuracy matrix")
    signed = 2*b-1
    return dict(balanced_percent=whole_world(100*b.mean(1)),signed=whole_world(signed.mean(1)),
                archived_partial=whole_world(1000*np.maximum(0,signed).mean(1)),
                illustrative_only=1000*max(0,float(signed.mean())))


def replay(blob):
    data = {k:[[] for _ in range(5)] for k in REGISTRY}
    for m,i,b in parse(blob):
        data[m][i].append(b)
    if any(len(row)!=133 for group in data.values() for row in group):
        raise ValueError("unexpected coverage")
    return dict(protocol="R2 arithmetic",official=False,original_sha256=PIN,
                results={m:aggregate(values) for m,values in data.items()})


if __name__=="__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("source",type=Path)
    cmd.add_argument("--out",required=True,type=Path)
    args = cmd.parse_args()
    result = replay(args.source.read_bytes())
    with args.out.open("x",encoding="utf8") as file:
        json.dump(result,file,indent=2,allow_nan=False)

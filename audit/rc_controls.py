"""Independent arithmetic replay for RC public diagnostic ledgers."""
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]/"docs"


def load(name):
    return json.loads((ROOT/(name+".json")).read_bytes())


def audit():
    if not __debug__:
        raise ValueError("assertions are required")
    cs = load("composition-spatial")
    checked = 0
    for group in cs.values():
        if not isinstance(group,dict) or "cells" not in group:
            continue
        for measure in group["cells"].values():
            h = measure["hits"]
            assert len(h)==20 and min(h)>=0 and max(h)<=group["n"]
            assert abs(measure["signed"]["mean"]-(2*sum(h)/20/group["n"]-1))<1e-12
            checked+=1
    assert checked==357
    ts = load("causal-streams")["results"]
    assert len(ts)==21
    assert all(len(t["rows"])==20 for t in ts.values())
    assert sum(r["n"] for t in ts.values() for r in t["rows"])==40320
    for t in ts.values():
        for r in t["rows"]:
            assert 0<=min(r["hits"].values())<=max(r["hits"].values())<=r["n"]
    ax = load("address-composition")["results"]
    assert len(ax)==6
    for cfg in ax.values():
        hits=np.array([w["hits"] for w in cfg["worlds"]])
        assert hits.shape==(20,2,8,6) and hits.min()>=0 and hits.max()<=64
        assert (hits[...,0]==64).all()

    margins = load("margin-controls")
    cells = list(margins["cells"].values())
    assert len(cells)==19*7 and len(margins["overall"])==10
    for name,values in margins["overall"].items():
        h = np.array([c["results"][name]["hits"] for c in cells])
        n = np.array([c["n"] for c in cells])[:,None]
        assert h.shape==(133,20) and (h>=0).all() and (h<=n).all()
        assert abs(values["raw"][0]-(h/n).mean())<1e-8
        assert abs(values["signed"][0]-(2*h/n-1).mean())<1e-8
        assert values["saturated"]==int((h==n).all(axis=1).sum())
    print("CS1 signed means, TS1 counts, AX1 array checks and MC1 averages passed")


if __name__=="__main__":
    audit()

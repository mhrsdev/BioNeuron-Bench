"""M1. Direct development evidence, unverified outside trusted adapters."""
import argparse
from copy import deepcopy
from dataclasses import asdict, dataclass
import json
from pathlib import Path

import numpy as np

from .api import Unsupported
from .signed_metrics import whole_world

SEEDS = (381,809,1193,1417,2673)


def integer_vector(groups):
    x = np.asarray(groups)
    if (x.ndim!=1 or x.dtype.kind not in "iu" or not len(x)
            or any(isinstance(z,(bool,np.bool_)) for z in groups)):
        raise ValueError("expected integer group assignments")
    return x


def adjusted_rand(reference,predicted):
    a,b = map(integer_vector,(reference,predicted))
    if len(a)!=len(b):
        raise ValueError("incomplete partition")
    _,x,counts = np.unique(a,return_inverse=True,return_counts=True)
    if len(counts) in (1,len(a)):
        raise ValueError("uninformative reference")
    _,y,groups = np.unique(b,return_inverse=True,return_counts=True)
    _,cells = np.unique(np.column_stack((x,y)),axis=0,return_counts=True)

    def pairs(ns):
        return sum(int(n)*(int(n)-1)//2 for n in ns)

    total = pairs([len(a)])
    left,right = pairs(counts),pairs(groups)
    expected_scaled = left*right
    denominator = (left+right)*total-2*expected_scaled
    if denominator==0:
        raise ValueError("undefined ARI")
    return 2*(pairs(cells)*total-expected_scaled)/denominator


class Constant:
    def observe(self,x):
        pass

    def assign(self,x):
        return 0


class Prototypes:
    def __init__(self):
        self.centers = []
        self.counts = []

    def assign(self,x):
        if not self.centers:
            return 0
        return int(np.argmin(np.linalg.norm(np.asarray(self.centers)-x,axis=1)))

    def observe(self,x):
        j = self.assign(x)
        if not self.centers or (len(self.centers)<8 and np.linalg.norm(self.centers[j]-x)>1.5):
            self.centers.append(x.copy())
            self.counts.append(1)
        else:
            self.counts[j] += 1
            self.centers[j] += (x-self.centers[j])/self.counts[j]

def organization(adapter,seed):
    if not all(callable(getattr(adapter,a,None)) for a in ("observe","assign")):
        raise Unsupported("unlabeled update and query interfaces required")
    rng = np.random.default_rng(seed)
    q,_ = np.linalg.qr(rng.normal(size=(8,8)))
    centers = 2*q[:3]

    def group(n):
        ids = rng.permutation(np.repeat(np.arange(3),n))
        x = centers[ids]+rng.normal(0,.15,size=(len(ids),8))
        return x,ids

    training,_ = group(32)
    probe,truth = group(16)
    shuffled = rng.permutation(truth)

    def examine():
        obj = deepcopy(adapter)
        groups = [obj.assign(x.copy()) for x in probe]
        return dict(ari=adjusted_rand(truth,groups),chance=adjusted_rand(shuffled,groups),
                    k=len(set(groups)),assignments=[int(g) for g in groups])

    initial = examine()
    for x in training:
        adapter.observe(x.copy())
    learned = examine()
    return dict(truth=truth.tolist(),permuted=shuffled.tolist(),initial=initial,
                learned=learned,delta=learned["ari"]-initial["ari"])


@dataclass(frozen=True)
class Edit:
    source: int
    target: int
    previous: float
    current: float


def topology(a,n):
    x = np.asarray(a)
    if (x.shape!=(n,n) or x.dtype.kind not in "fiu" or not np.isfinite(x).all()
            or np.any(x.diagonal()!=0)):
        raise ValueError("invalid topology")
    return x.astype(float,copy=True)


def replay(previous,present,edits):
    n = len(previous)
    a,b = topology(previous,n),topology(present,n)
    born = died = changes = 0
    occupied = peak = int(np.count_nonzero(a))
    for edit in edits:
        i,j = edit.source,edit.target
        if type(i)!=int or type(j)!=int or not 0<=i<n or not 0<=j<n or i==j:
            raise ValueError("invalid edge")
        p,q = edit.previous,edit.current
        if (type(p) not in (float,int) or type(q) not in (float,int)
                or not np.isfinite([p,q]).all() or a[i,j]!=p or p==q):
            raise ValueError("stale or invalid event")
        if p==0:
            born += 1
            occupied += 1
        elif q==0:
            died += 1
            occupied -= 1
        else:
            changes += 1
        peak = max(peak,occupied)
        a[i,j] = q
    if not np.array_equal(a,b):
        raise ValueError("unreported changes")
    return dict(births=born,deaths=died,reweighted=changes,peak=peak)


class Coactivity:
    def __init__(self,freeze=False):
        self.weights = np.zeros((16,16))
        self.freeze = freeze
        self.steps = 0

    def snapshot(self):
        return self.weights.copy()

    def observe(self,x):
        self.steps += 1
        if self.freeze and self.steps>16:
            return []
        events = []
        for i in np.flatnonzero(x).tolist():
            for j in range(16):
                w = float(self.weights[i,j])
                z = float(i!=j and x[j])
                if w!=z:
                    events.append(Edit(i,j,w,z))
                    self.weights[i,j] = z
        return events


def expected(groups):
    a = np.zeros((16,16))
    for group in groups:
        a[np.ix_(group,group)] = 1.
    np.fill_diagonal(a,0.)
    return a


def overlap(observed,reference):
    present = int(np.count_nonzero(observed))
    wanted = int(np.count_nonzero(reference))
    shared = int(np.count_nonzero((observed!=0)&(reference!=0)))
    return dict(shared=shared,recall=shared/wanted,precision=shared/present if present else None)


def structure(adapter,seed):
    if not all(callable(getattr(adapter,a,None)) for a in ("snapshot","observe")):
        raise Unsupported("structural adapter incomplete")
    rng = np.random.default_rng(seed)
    blocks = rng.permutation(16).reshape(4,4)
    graph = topology(adapter.snapshot(),16)
    if np.any(graph):
        raise ValueError("empty graph required at initialization")
    phases = []
    for groups in (blocks,blocks.T):
        reference = expected(groups)
        start = graph.copy()
        stable = start!=0
        before = overlap(graph,reference)
        ledger = []
        for _ in range(4):
            for subset in rng.permutation(groups):
                x = np.zeros(16)
                x[subset] = 1.
                edits = list(adapter.observe(x.copy()))
                updated = topology(adapter.snapshot(),16)
                counts = replay(graph,updated,edits)
                for e in edits:
                    if e.current==0:
                        stable[e.source,e.target] = False
                ledger.append(dict(active=subset.tolist(),events=[asdict(e) for e in edits],
                                   counts=counts,graph=updated.tolist()))
                graph = updated
        measures = {k:sum(item["counts"][k] for item in ledger)
                    for k in ("births","deaths","reweighted")}
        phases.append(dict(groups=groups.tolist(),before=before,after=overlap(graph,reference),
                           surviving=int(stable.sum()),peak=max(s["counts"]["peak"] for s in ledger),
                           turnover=measures["births"]+measures["deaths"],**measures,
                           ledger=ledger))
    return phases


def panel():
    runs = []
    for seed in SEEDS:
        runs.append(dict(seed=seed,prototype=organization(Prototypes(),seed),
                         constant=organization(Constant(),seed),
                         plastic=structure(Coactivity(),seed),
                         frozen=structure(Coactivity(freeze=True),seed)))
    effects = dict(ari_delta=whole_world([r["prototype"]["delta"] for r in runs]),
                   ari_null=whole_world([r["constant"]["delta"] for r in runs]),
                   switched_recall_delta=whole_world([r["plastic"][1]["after"]["recall"]
                                                       -r["frozen"][1]["after"]["recall"] for r in runs]))
    return dict(protocol="M1 synthetic calibration",official=False,runs=runs,effects=effects)


if __name__=="__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out",required=True)
    with Path(cli.parse_args().out).open("x",encoding="utf8") as handle:
        result = panel()
        json.dump(result,handle,allow_nan=False)
        print(json.dumps(result["effects"],indent=2))

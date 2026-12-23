"""Public paired invariance and reversal controls. No score path."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import psutil

from .balanced_programs import OPS
from .engine import interval


NAMES = ("aligned", "raw", "spurious", "marker", "delayed", "last",
         "delayed_before", "delayed_after", "last_before", "last_after")


def require(value):
    if not value:
        raise ValueError("GI1 control failed")


def encode(flags, values, program):
    start = tuple((v+sum(flags))%4 for v in values)
    for op in reversed(program):
        start = tuple(OPS[op].index(v) for v in start)
    return (flags, start, program)


def render(x):
    flags, symbols, program = x
    for index in program:
        symbols = tuple(OPS[index][v] for v in symbols)
    return flags, symbols


def generate(index, level):
    rng = np.random.default_rng([523941,index,level])
    depth = 1 << ((level-1)//2)
    bias = int(rng.integers(4))
    offsets = tuple(rng.permutation(4).tolist())
    support = [[],[]]
    for env in (0,1):
        flags = [(0,0),(1,0),(0,1)]*16
        rng.shuffle(flags)
        for fg in flags:
            v = int(rng.integers(4))
            program = tuple(rng.integers(24,size=depth).tolist())
            for varied in (0,1):
                values = tuple((v+env*varied*k)%4 for k in offsets)
                support[varied].append((encode(fg,values,program),values))
    probes = []
    for _ in range(48):
        values = tuple(rng.permutation(4).tolist())
        program = tuple(rng.integers(24,size=depth).tolist())
        probes.append((encode((1,1),values,program),values))
    mask = (rng.random(48)<.7).tolist()
    return support, probes, mask, bias


class Fit:
    """One additive hypothesis per candidate. No generator, world or truth access."""
    def __init__(self):
        self.vote = [0]*4
        self.first = {}
        self.valid = [True]*4

    def estimate(self, x):
        fg, values = render(x)
        return [self.apply(j,fg,values) for j in range(4)]

    def apply(self,j,fg,values):
        b = self.first.get((0,0),(0,)*4)[j]
        f = self.first.get((1,0),(b,)*4)[j]-b
        g = self.first.get((0,1),(b,)*4)[j]-b
        return (values[j]+b+fg[0]*f+fg[1]*g)%4

    def update(self,x,y):
        fg, values = render(x)
        diff = tuple((y-v)%4 for v in values)
        old = self.first.setdefault(fg,diff)
        self.valid = [ok and a==b for ok,a,b in zip(self.valid,diff,old)]
        self.vote[y] += 1
        self.last = y

    def frozen(self,x):
        fg, values = render(x)
        j = self.valid.index(True)
        k = self.valid.index(False) if False in self.valid else 0
        return (self.apply(j,fg,values),(values[j]+self.first[0,0][j])%4,
                self.apply(k,fg,values),self.vote.index(max(self.vote)))


class Online:
    def __init__(self,last):
        self.last = last
        self.residual = 0

    def predict(self,base):
        return ((base+self.residual)%4,self.last)

    def update(self,base,label):
        self.last = label
        self.residual = (label-base)%4


def probe(frozen,labels,last,mask,delay):
    model = Online(last)
    hits = [0]*len(NAMES)
    history = []
    known = False
    for t,row in enumerate(frozen):
        decisions = row+model.predict(row[0])
        history.append(decisions)
        truth = labels[t]
        for k,v in enumerate(decisions):
            hits[k] += int(v==truth)
        hits[6+known] += int(decisions[4]==truth)
        hits[8+known] += int(decisions[5]==truth)
        due = t-delay
        if due>=0 and mask[due]:
            model.update(frozen[due][0],labels[due])
            known = True
    return hits,history


def digest(records):
    return sha256(json.dumps(records,separators=(",",":")).encode()).hexdigest()


def cell(index,level):
    support, probes, mask, bias = generate(index,level)
    delay = (level-1)//2
    due = [i+delay for i,take in enumerate(mask) if take and i+delay < 48]
    before = due[0]+1 if due else 48
    require(support[0][:48]==support[1][:48])
    records = []
    for varied, train in enumerate(support):
        logs = []
        inputs = [x for x,_ in train+probes]
        targets, decisions = [],[]
        for role in range(4):
            model = Fit()
            train_y = []
            pre = []
            for x,v in train:
                pre.append(model.estimate(x))
                y = (v[role]+bias)%4
                model.update(x,y)
                train_y.append(y)
            require(sum(model.valid)==(1 if varied else 4))
            frozen = [model.frozen(x) for x,_ in probes]
            counts, role_y, role_decisions = [],[],[]
            for shift in range(4):
                labels = [(v[role]+bias+shift)%4 for _,v in probes]
                hits,hist = probe(frozen,labels,model.last,mask,delay)
                counts.append(hits)
                role_y.append(labels)
                role_decisions.append(hist)
                if varied:
                    require(hits[0]==48*(shift==0) and hits[1]==48*(shift==2))
                    require(hits[7]==48-before)
                    if shift==0:
                        require(hits[2]==0)
            require(sum(h[6] for h in counts)==before and sum(h[8] for h in counts)==before)
            require(all(history[:before]==role_decisions[0][:before] for history in role_decisions))
            targets.append((train_y,role_y))
            decisions.append((pre,role_decisions))
            logs.append(counts)
        if not varied:
            require(sum(role[0][0] for role in logs)==48)
            for _,histories in decisions:
                require([r[:4] for r in histories[0]]==[r[:4] for r in decisions[0][1][0]])
        records.append(dict(hits=logs,input_sha=digest(inputs),target_sha=digest(targets),
                            predictions_sha=digest(decisions)))
    return dict(index=index,level=level,delay=delay,selected=sum(mask),released=len(due),
                before=before,mask_sha=digest(mask),arms=records)


def summarize(cells):
    # Shape: independent world, level, environment, role, shift, control.
    hits = np.array([[arm["hits"] for arm in c["arms"]] for c in cells])
    hits = hits.reshape(20,12,2,4,4,len(NAMES))
    raw = hits[:,:,:,:,:,:6].mean(axis=3)/48
    summary = []
    for level in range(13):
        a = raw[:,level-1] if level else raw.mean(axis=1)
        paired = interval(a[:,1,0,0]-a[:,0,0,0])
        scores = []
        for arm in range(2):
            scores.append([[interval((a[:,arm,shift,j]-.25)/.75)
                            for j in range(6)] for shift in range(4)])
        summary.append(dict(level=level,paired_accuracy=paired,signed=scores))
    return summary


def run():
    start = perf_counter()
    proc = psutil.Process()
    cells = []
    rss = 0
    for index in range(20):
        for level in range(1,13):
            cells.append(cell(index,level))
            rss = max(rss,proc.memory_info().rss)
            require(perf_counter()-start<120)
    results = summarize(cells)
    elapsed = perf_counter()-start
    require(elapsed<120)
    return dict(version="GI1",official=False,bns=None,names=NAMES,arms=["repeated","varied"],
                cells=cells,levels=results,seconds=elapsed,energy_j=None,gpu=None,
                sampled_rss=max(rss,proc.memory_info().rss))


if __name__ == "__main__":
    report = run()
    with Path(sys.argv[1]).open("x",encoding="utf8",newline="\n") as out:
        json.dump(report,out,separators=(",",":"),allow_nan=False)
        out.write("\n")

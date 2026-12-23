"""TS2. Trusted current-symbol callbacks for delayed and driven sequence controls."""
import argparse
from array import array
from collections import Counter, deque
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
from sys import getsizeof
from time import perf_counter, process_time

import psutil

from .api import Unsupported
from .causal_worlds import interval, wire, require

LAGS = (2,3,4,6,9,13,20,30,45,68,102,153)
TRACKS = ("temporal","sequence")
ARMS = ("ring","reverse","sorted","short","current","zero","clock","estimate")


class Reader:
    """Only the first four controls retain observations across the disclosed delay."""
    __slots__ = ("arm","history","tick")

    def __init__(self,arm,d):
        self.arm = ARMS.index(arm)
        length = d if self.arm<3 else d-1 if self.arm==3 else 0
        self.history = bytearray(length)
        self.tick = 0

    def step(self,x,u):
        arm = self.arm
        if arm<4:
            i = self.tick % len(self.history)
            old = self.history[i]
            self.history[i] = x
            diff = x-old
            if arm==1:
                diff = -diff
            if arm==2:
                diff = abs(diff)
        else:
            diff = x if arm==4 else 0
        out = self.tick if arm==6 else diff+(u or 0)
        self.tick += 1
        return out%4

    def bytes(self):
        return getsizeof(self)+getsizeof(self.history)+2*28


class Estimate:
    """Online modes, using observations only. The readiness flag is local state."""
    __slots__ = ("counts","prior","temporal")

    def __init__(self,track,d):
        self.temporal = int(track=="temporal")
        self.counts = array("I",[0])*(4 if self.temporal else 64)
        self.prior = -1

    def step(self,x,u):
        table = self.counts
        if self.temporal:
            answer = (x-table.index(max(table)))%4
            table[x] += 1
            return answer
        if self.prior>=0:
            table[self.prior+x] += 1
        if u is None:
            self.prior = -1
            return 0
        self.prior = (4*x+u)*4
        row = table[self.prior:self.prior+4]
        return row.index(max(row))

    def bytes(self):
        return getsizeof(self)+getsizeof(self.counts)+2*28


def factory(name):
    require(name in ARMS)
    if name=="estimate":
        return Estimate
    return lambda track,lag: Reader(name,lag)


def symmetry():
    groups = {}
    reverse = sorted_hits = 0
    for a,b,u in product(range(4),repeat=3):
        target = (a-b+u)%4
        groups.setdefault((min(a,b),max(a,b),u),Counter())[target] += 1
        reverse += target==(b-a+u)%4
        sorted_hits += target==(abs(a-b)+u)%4
    best = sum(max(group.values()) for group in groups.values())
    require((reverse,sorted_hits,best)==(32,48,48))
    return dict(n=64,reverse=reverse,sorted=sorted_hits,best_unordered=best)


def charge(model):
    value = model.bytes()
    require(type(value) is int and 0<value<2**53)
    return value


def evaluate(make, track, level, world, n=1000):
    """Trusted factory(track, lag). Unsupported may be declared only at construction."""
    require(type(world) is int and world>=0 and type(level) is int and 1<=level<=12)
    require(track in TRACKS and type(n) is int and 0<n<=1000)
    d = LAGS[level-1]
    seed = 943000+100*world+level
    meta = dict(track=track,level=level,world=world,lag=d,requested=n,seed=seed,
                eligible=False,official=False,energy_j=None,physical_bytes=None)
    try:
        model = make(track,d)
    except Unsupported:
        return dict(**meta,status="unsupported",n=None,correct=None,confusion=None,
                    initial=None,peak=None,final=None)
    rng = Random(seed)
    matrix = [[0]*4 for _ in range(4)]
    history = deque(maxlen=d)
    symbols,inputs,replies,labels = (sha256() for _ in range(4))
    initial = peak = charge(model)
    even = 0
    for t in range(d+n+1):
        if t<=d:
            x = rng.randrange(4)
        else:
            x = upcoming
        scored = d<=t<d+n
        innovation = rng.randrange(4) if scored else None
        u = innovation if track=="sequence" else None
        symbols.update(bytes([x]))
        inputs.update(bytes([x,4 if u is None else u]))
        answer = model.step(x,u)
        require(type(answer) is int and 0<=answer<4)
        replies.update(bytes([answer]))
        final = charge(model)
        peak = max(peak,final)
        if scored:
            difference = (x-history[0])%4
            upcoming = (difference+innovation)%4
            target = difference if track=="temporal" else upcoming
            matrix[target][answer] += 1
            even += difference%2==0
            labels.update(bytes([target]))
        history.append(x)
    require(sum(map(sum,matrix))==n)
    return dict(**meta,status="tested",n=n,correct=sum(matrix[i][i] for i in range(4)),
                confusion=matrix,even=even,initial=initial,peak=peak,final=final,
                symbols=symbols.hexdigest(),inputs=inputs.hexdigest(),targets=labels.hexdigest(),
                predictions=replies.hexdigest(),calls=d+n+1,terminal=x)


def cell(level,world,n=1000):
    data = {track:{name:evaluate(factory(name),track,level,world,n) for name in ARMS}
            for track in TRACKS}
    require(len({r["symbols"] for results in data.values() for r in results.values()})==1)
    for results in data.values():
        require(len({(r["inputs"],r["targets"]) for r in results.values()})==1)
        require(results["ring"]["correct"]==n)
        require(results["reverse"]["correct"]==results["ring"]["even"])
    return dict(level=level,world=world,tracks=data)


def panel():
    rows,stats = [],[]
    for level in range(1,13):
        cells = [cell(level,w) for w in range(5)]
        rows.extend(cells)
        for track,arm in product(TRACKS,ARMS):
            rates = [c["tracks"][track][arm]["correct"]/1000 for c in cells]
            stats.append(dict(level=level,track=track,arm=arm,accuracy=interval(rates),
                              signed=interval((4*x-1)/3 for x in rates),
                              gap=interval(1-x for x in rates)))
    return dict(version="TS2",eligible=False,official=False,score=None,
                symmetry=symmetry(),cells=rows,levels=stats,interval=["mean","lower","upper"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    path = parser.parse_args().output
    if path.exists() or path.is_symlink() or path.suffix!=".json":
        parser.error("Use a fresh .json file")
    start,cpu = perf_counter(),process_time()
    raw = wire(panel())
    with path.open("xb") as f:
        f.write(raw)
    print(json.dumps(dict(sha256=sha256(raw).hexdigest(),wall_s=perf_counter()-start,
                          cpu_s=process_time()-cpu,
                          peak_wset_bytes=getattr(psutil.Process().memory_info(),"peak_wset",None))))


if __name__=="__main__":
    main()

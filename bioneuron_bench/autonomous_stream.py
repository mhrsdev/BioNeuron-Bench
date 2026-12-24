"""AS1. Causal callback timing with raw symbols alone, for trusted programs."""
import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from random import Random
from time import perf_counter, process_time

import psutil

from .api import Unsupported
from .causal_worlds import interval, require, wire

ARMS = ("consistent","ordered","sorted","first","bag","cycle")
TRACKS = ("fixed","fresh")


@lru_cache(maxsize=1)
def squares():
    rows = tuple(permutations(range(4)))

    def build(prefix):
        if len(prefix)==16:
            yield prefix
        else:
            for row in rows:
                if all(x not in prefix[j::4] for j,x in enumerate(row)):
                    yield from build(prefix+row)

    tables = tuple(build(()))
    require(len(set(tables))==len(tables)==576)
    require(all(sorted(t[j::4])==list(range(4)) and
                sorted(t[4*j:4*j+4])==list(range(4)) for t in tables for j in range(4)))
    return tables


def unordered_bound(table):
    equal = sum(table[i*4+j]==table[j*4+i] for i in range(4) for j in range(i))
    return (10+equal)/16


def mode(counts):
    return counts.index(max(counts))


class Control:
    def __init__(self,groups,arm):
        require(arm in ARMS)
        self.arm = arm
        self.length = groups*4
        self.position = self.completed = self.used = 0
        self.counts = [[0]*4 for _ in range(16)]
        self.active = list(squares()) if arm=="consistent" else None
        self.sizes = []

    def index(self):
        a,b = self.first,self.last
        if self.arm=="sorted":
            a,b = sorted((a,b))
        elif self.arm=="first":
            b = 0
        elif self.arm=="bag":
            a = b = 0
        return 4*a+b

    def step(self,x):
        pos = self.position
        if pos==self.length:
            j = self.index()
            if self.active is not None:
                self.active = [t for t in self.active if t[j]==x]
            self.counts[j][x] += 1
            self.completed += 1
            self.position = self.used = 0
            return 0
        if pos==0:
            self.first = x
        if pos==self.length-4:
            self.last = x
        self.position += 1
        self.used |= 1<<x
        if self.position%4:
            return next(k for k in range(4) if not self.used & (1<<k))
        self.used = 0
        if self.position<self.length:
            return 0
        if self.arm=="cycle":
            return self.completed%4
        j = self.index()
        if self.active is not None:
            self.sizes.append(len(self.active))
            votes = [0]*4
            for t in self.active:
                votes[t[j]] += 1
            return mode(votes)
        return mode(self.counts[j])


def stream(groups,seed,table,n):
    order, foil = Random(seed+100000),Random(seed+200000)
    for _ in range(n):
        for j in range(groups):
            group = order.sample(range(4),4)
            if j==0:
                first = group[0]
            yield from group
        yield table[first*4+group[0]] if table is not None else foil.randrange(4)


def evaluate(factory,level,world,condition,n=256):
    """Call factory(groups) once. Subsequent callbacks receive exactly one integer."""
    require(type(level) is int and 1<=level<=12 and type(world) is int and world>=0)
    require(condition in TRACKS and type(n) is int and 16<n<=256)
    groups = level+1
    seed = 1054000 + 100*world + level
    table = squares()[Random(seed).randrange(576)] if condition=="fixed" else None
    result = dict(level=level,world=world,seed=seed,condition=condition,official=False,
                  eligible=False,requested=n,energy_j=None,model_bytes=None)
    try:
        model = factory(groups)
    except Unsupported:
        return dict(**result,status="unsupported",correct=None,n=None,transitions=None)
    width = 4*groups+1
    seen,positions = set(),Counter()
    tape,prefix,replies = sha256(),sha256(),sha256()
    matrix = [[0]*4 for _ in range(4)]
    hits = early = novel = filler = total = 0
    previous = None
    consistency = type(model) is Control and model.arm=="consistent"
    for i,x in enumerate(stream(groups,seed,table,n)):
        block,position = divmod(i,width)
        tape.update(bytes([x]))
        if position==width-1:
            # The previous prediction is judged before exposing x to the model.
            matrix[x][previous] += 1
            ok = previous==x
            early += ok and block<16
            novel += ok and (a,b) not in seen
            seen.add((a,b))
            hits += ok
            if consistency and table is not None:
                size = model.sizes[-1]
                require(size>0 and (size!=1 or ok))
        else:
            prefix.update(bytes([x]))
            if position==0:
                a = x
            if position==width-5:
                b = x
            if i:
                filler += previous==x
        positions[position] += 1
        if i:
            total += previous==x
        previous = model.step(x)
        require(type(previous) is int and 0<=previous<4)
        replies.update(bytes([previous]))
    require(i+1==n*width and set(positions.values())=={n} and total==hits+filler)
    if consistency and table is not None:
        require(table in model.active)
    return dict(**result,status="tested",groups=groups,n=n,correct=hits,confusion=matrix,
                calls=i+1,transitions=i,transition_hits=total,filler_hits=filler,
                first16=early,later=hits-early,novel=len(seen),novel_hits=novel,
                repeated=n-len(seen),repeated_hits=hits-novel,
                tape=tape.hexdigest(),prefix=prefix.hexdigest(),predictions=replies.hexdigest(),
                candidates=model.sizes if consistency else None)


def cell(level,world,n=256):
    runs = {}
    for track in TRACKS:
        arms = {arm:evaluate(lambda g:Control(g,arm),level,world,track,n) for arm in ARMS}
        require(len({(r["tape"],r["filler_hits"]) for r in arms.values()})==1)
        require(len(arms["consistent"]["candidates"])==n)
        runs[track] = arms
    require(len({r["prefix"] for arms in runs.values() for r in arms.values()})==1)
    require(runs["fixed"]["cycle"]["filler_hits"]==runs["fresh"]["cycle"]["filler_hits"])
    seed = 1054000+100*world+level
    table = squares()[Random(seed).randrange(576)]
    return dict(level=level,world=world,best_unordered=unordered_bound(table),arms=runs)


def panel():
    rows,stats = [],[]
    for level in range(1,13):
        group = [cell(level,w) for w in range(5)]
        rows.extend(group)
        def rates(track,arm):
            return [c["arms"][track][arm]["correct"]/256 for c in group]
        def diff(left,right):
            return interval(x-y for x,y in zip(left,right))
        summaries = {}
        for arm in ARMS:
            a,b = rates("fixed",arm),rates("fresh",arm)
            summaries[arm] = dict(fixed=interval(a),fresh=interval(b),difference=diff(a,b))
        stats.append(dict(level=level,arms=summaries,ordered_minus_sorted={
            t:diff(rates(t,"ordered"),rates(t,"sorted")) for t in TRACKS}))
    return dict(version="AS1",official=False,score=None,eligible=False,interval=["mean","low","high"],
                cells=rows,levels=stats,squares=len(squares()))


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

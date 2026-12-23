"""HR1. Public streaming horizon controls, no adjudication."""
import argparse
from collections import OrderedDict, deque
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from struct import pack
from sys import getsizeof
from time import perf_counter_ns as clock, process_time_ns

import psutil

from .causal_worlds import interval

ARMS = ("bounded","sized","lag","latest","counter")
REGIMES = ("unique","overwrite")
BLOCK = 4200


def require(value):
    if not value:
        raise ValueError("HR1 invariant failed")


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


class Store:
    __slots__ = ("table","capacity","replaced","evicted")

    def __init__(self, size):
        self.table = OrderedDict()
        self.capacity = size
        self.replaced = self.evicted = 0

    def write(self, a, x, b, y):
        for key, value in ((a,x),(b,y)):
            if key in self.table:
                self.table.move_to_end(key)
                self.replaced += 1
            elif len(self.table)==self.capacity:
                self.table.popitem(last=False)
                self.evicted += 1
            self.table[key] = value

    def read(self, key):
        value = self.table.get(key)
        return (0,False) if value is None else (value,True)

    def size(self):
        return getsizeof(self)+3*28+getsizeof(self.table)+56*len(self.table)


class Ring:
    __slots__ = ("values","cursor","filled")

    def __init__(self, size):
        self.values = bytearray(size)
        self.cursor = self.filled = 0

    def write(self, a, x, b, y):
        self.values[self.cursor] = x
        self.cursor = (self.cursor+1)%len(self.values)
        self.filled = min(self.filled+1,len(self.values))

    def read(self, key):
        return self.values[self.cursor], None

    def size(self):
        return getsizeof(self)+56+getsizeof(self.values)


class Counter:
    __slots__ = ("value",)

    def __init__(self):
        self.value = 0

    def write(self, a, x, b, y):
        pass

    def read(self, key):
        out = self.value
        self.value = (out+1)%4
        return out,None

    def size(self):
        return getsizeof(self)+28


def create(arm, h):
    require(arm in ARMS)
    if arm=="counter":
        return Counter()
    if arm in ("lag","latest"):
        return Ring(1 if arm=="latest" else h//2+1)
    return Store(128 if arm=="bounded" else h+2)


def idle(h):
    table = Store(128)
    table.write(1,3,2,0)
    for i in range(h):
        require(table.read(i+3)==(0,False))
    require(table.read(1)==(3,True))
    return True


def trial(seed, h, regime, arm, n=1000):
    require(regime in REGIMES and 0<n<=1000 and 100<=h<=6400 and h%2==0)
    require(getsizeof(0)==getsizeof((1<<30)-1)==28)
    start, cpu = clock(), process_time_ns()
    keys = Random(seed).sample(range(1<<30),3*BLOCK)
    values, slots = Random(seed+100000), Random(seed+200000)
    model = create(arm,h)
    table = isinstance(model,Store)
    capacity = h//2+1
    queue = deque()
    digest, answers, target = sha256(),sha256(),sha256()
    confusion = [[0]*4 for _ in range(4)]
    slot_count, slot_ok = [0,0], [0,0]
    hits = 0 if table else None
    ready = peak = 0
    cycles = h//2+n
    for i in range(cycles):
        key = keys[i]
        other = keys[BLOCK+(i if regime=="unique" else 0)]
        x,y,slot = values.randrange(4),values.randrange(4),slots.randrange(2)
        write = (key,x,other,y) if slot==0 else (other,y,key,x)
        digest.update(pack(">BIBIB",0,*write))
        now = clock()
        model.write(*write)
        ready += clock()-now
        peak = max(peak,model.size())
        if i<n:
            queue.append((2*i,key,x,slot,write[1]))
        require(len(queue)<=capacity)
        if i<h//2:
            query = keys[2*BLOCK+i]
        else:
            sent,query,label,pos,first = queue.popleft()
            require((2*i+1)-sent-1==h)
        digest.update(pack(">BI",1,query))
        now = clock()
        guess,hit = model.read(query)
        ready += clock()-now
        require(type(guess) is int and 0<=guess<4)
        answers.update(bytes([guess]))
        if i<h//2:
            require(not hit)
            continue
        target.update(pack(">IBB",query,label,pos))
        confusion[label][guess] += 1
        slot_count[pos] += 1
        slot_ok[pos] += guess==label
        if table:
            newer = h+1-pos if regime=="unique" else h//2+1
            expect = newer < model.capacity
            require(hit==expect and guess==(label if hit else 0))
            hits += int(hit)
        elif arm=="lag":
            require(guess==first)
        elif arm=="counter":
            require(guess==i%4)
        else:
            require(guess==write[1])
    require(not queue and sum(slot_count)==n)
    if table:
        require(model.replaced==(cycles-1 if regime=="overwrite" else 0))
        require(len(model.table)==2*cycles-model.replaced-model.evicted)
    elapsed, cpu = clock()-start, process_time_ns()-cpu
    require(elapsed>ready>0)
    return dict(arm=arm,h=h,regime=regime,n=n,events=2*cycles,reads=cycles,writes=2*cycles,
                replacements=model.replaced if table else None,evictions=model.evicted if table else None,
                resident=len(model.table) if table else getattr(model,"filled",0),peak_bytes=peak,
                hits=hits,correct=sum(slot_ok),slots=slot_count,slot_correct=slot_ok,
                confusion=confusion,histogram=list(map(sum,confusion)),wall_ns=elapsed,cpu_ns=cpu,
                ready_ns=ready,adapter_eps=2*cycles*1e9/ready,eps=2*cycles*1e9/elapsed,
                qps=n*1e9/elapsed,inputs=digest.hexdigest(),targets=target.hexdigest(),
                predictions=answers.hexdigest())


def cell(level, world, n=1000):
    seed = 817000 + 100*world + level
    horizons = [100,100*2**((level+1)//2)]
    order = [(h,r,a) for h in horizons for r in REGIMES for a in ARMS]
    Random(seed+300000).shuffle(order)
    rows = [trial(seed,h,r,a,n) for h,r,a in order]
    require(len({r["targets"] for r in rows})==1)
    for h in horizons:
        for regime in REGIMES:
            require(len({r["inputs"] for r in rows if r["h"]==h and r["regime"]==regime})==1)
    result = dict(level=level,world=world,seed=seed,horizons=horizons,
                  idle=[idle(h) for h in horizons],rows=rows)
    return dict(**result,sha256=sha256(canonical(result)).hexdigest())


def contrasts(cells):
    pairs = []
    scaled = cells[0]["horizons"][1]
    data = [{(r["h"],r["regime"],r["arm"]):r for r in c["rows"]} for c in cells]
    for arm in ARMS:
        accuracy = {r:[(d[scaled,r,arm]["correct"]-d[100,r,arm]["correct"])/d[scaled,r,arm]["n"]
                       for d in data] for r in REGIMES}
        diff = interval((d[scaled,"unique",arm]["correct"]-d[scaled,"overwrite",arm]["correct"])
                        /d[scaled,"unique",arm]["n"] for d in data)
        for r in REGIMES:
            ratios = {metric:interval(d[scaled,r,arm][metric]/d[100,r,arm][metric] for d in data)
                      for metric in ("eps","adapter_eps","qps","peak_bytes")}
            acc = interval(d[scaled,r,arm]["correct"]/d[scaled,r,arm]["n"] for d in data)
            pairs.append(dict(regime=r,arm=arm,scaled_accuracy=acc,
                              accuracy_delta=interval(accuracy[r]),ratios=ratios,
                              scaled_unique_minus_overwrite=diff))
    return pairs


def panel():
    levels = []
    for level in range(1,13):
        cells = [cell(level,world) for world in range(5)]
        data = dict(level=level,cells=cells,contrasts=contrasts(cells))
        levels.append(dict(**data,sha256=sha256(canonical(data)).hexdigest()))
    return dict(version="HR1",official=False,eligible=False,score=None,joules=None,
                interval=["mean","lower","upper"],levels=levels)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    if args.output.exists() or args.output.is_symlink() or args.output.suffix!=".json":
        parser.error("Use a fresh .json file")
    start, cpu = clock(),process_time_ns()
    raw = canonical(panel())+b"\n"
    with args.output.open("xb") as f:
        f.write(raw)
    print(json.dumps(dict(sha256=sha256(raw).hexdigest(), wall_ns=clock()-start,
                          cpu_ns=process_time_ns()-cpu,
                          peak_wset_bytes=getattr(psutil.Process().memory_info(),"peak_wset",None))))


if __name__=="__main__":
    main()

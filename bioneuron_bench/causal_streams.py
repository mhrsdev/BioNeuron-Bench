"""TS1. One observation per callback on isolated synthetic streams."""
import argparse
from collections import Counter, deque
from itertools import permutations, product
import json
from pathlib import Path
from time import perf_counter

import numpy as np

from .engine import interval

LAGS = (2,3,5,8,13,21,34)
PULSE = np.array([1.,-1.]*4)


class Order:
    def __init__(self):
        self.seen = self.answer = self.last = 0

    def step(self, symbol):
        if symbol:
            self.answer ^= (self.seen >> symbol).bit_count() & 1
            self.seen |= 1 << (symbol-1)
            self.last = symbol & 1

    def predict(self):
        return self.answer, self.last, 0


class Ring:
    def __init__(self, lag):
        self.bits = deque(maxlen=lag)

    def step(self, bit):
        self.bits.append(bit)

    def predict(self):
        bits = self.bits
        return bits[0]^bits[-1], bits[-1], bits[1]^bits[-1], 0


class Integration:
    def __init__(self):
        self.audio = self.image = self.joint = 0

    def step(self, samples, frame):
        strength = samples @ PULSE / 8
        orientation = (frame[0,0]+frame[1,1]-frame[0,1]-frame[1,0])/2
        if abs(strength) > .5:
            self.audio = int(strength > 0)
        if abs(orientation) > .5:
            self.image = int(orientation < 0)
        if abs(strength) > .5 and abs(orientation) > .5:
            self.joint = int(strength > 0)^int(orientation < 0)

    def predict(self):
        return self.audio^self.image, self.audio, self.image, self.joint


def order(rng, lag):
    hits = Counter()
    ticks = 0
    for _ in range(16):
        prefix, suffix = map(int, rng.integers(4, size=2))
        traces = [[], []]
        symbols = list(permutations((1,2,3)))
        rng.shuffle(symbols)
        for a,b,c in symbols:
            y = int((a,b,c) not in ((1,2,3),(2,3,1),(3,1,2)))
            stream = [0]*prefix + [a] + [0]*lag + [b] + [0]*lag + [c] + [0]*suffix
            traces[y].append(stream)
            m = Order()
            for event in stream:
                m.step(event)
            ticks += len(stream)
            for key,p in zip(("order","last","constant"),m.predict()):
                hits[key] += int(p == y)
        assert np.array_equal(np.sort(traces[0],axis=0),np.sort(traces[1],axis=0))
        assert np.array_equal(np.sort(traces[0],axis=1),np.sort(traces[1],axis=1))
    return dict(n=96,ticks=ticks,hits=dict(hits),ones=48)


def sequence(rng, lag):
    hits = Counter()
    zero = repeated = ones = 0
    for _ in range(4):
        history = rng.integers(2,size=lag).tolist()
        zero += int(not any(history))
        reader = Ring(lag)
        for bit in history:
            reader.step(bit)
        seen = set()
        for _ in range(32):
            snapshot = tuple(history[-lag:])
            repeated += int(snapshot in seen)
            seen.add(snapshot)
            pred = reader.predict()
            y = int(history[-lag] != history[-1])
            for key,p in zip(("sequence","copy","short","constant"),pred):
                hits[key] += int(p == y)
            reader.step(y)
            history.append(y)
            ones += y
    return dict(n=128,ticks=4*(lag+32),hits=dict(hits),ones=ones,
                zero_prefixes=zero,repeated_states=repeated)


def integration(rng, lag):
    hits = Counter()
    ticks = 0
    for _ in range(16):
        before, after = map(int, rng.integers(4,size=2))
        i,j = rng.permutation([before,before+lag])
        t = before+lag+1+after
        a = rng.uniform(-.1,.1,(t,8))
        b = rng.uniform(-.1,.1,(t,2,2))
        labels = list(product(range(2),repeat=2))
        rng.shuffle(labels)
        check = [Counter(), Counter()]
        for x,z in labels:
            y = int(x != z)
            audio, image = a.copy(), b.copy()
            audio[i] += (2*x-1)*PULSE
            image[j] += np.eye(2) if z == 0 else np.fliplr(np.eye(2))
            check[y]["audio", audio.tobytes()] += 1
            check[y]["image", image.tobytes()] += 1
            reader = Integration()
            for samples,frame in zip(audio,image):
                reader.step(samples.copy(), frame.copy())
            ticks += t
            for key,p in zip(("integration","audio","image","joint"),reader.predict()):
                hits[key] += int(p==y)
        assert check[0] == check[1]
    return dict(n=64,ticks=ticks,hits=dict(hits),ones=32)


def run():
    start = perf_counter()
    results = {}
    for axis,fn in enumerate((order,sequence,integration)):
        name = fn.__name__
        for level,lag in enumerate(LAGS,1):
            rows = [fn(np.random.default_rng([31021,axis,level,i]),lag) for i in range(20)]
            aggregate = {}
            for key in rows[0]["hits"]:
                a = np.array([r["hits"][key]/r["n"] for r in rows])
                aggregate[key] = dict(accuracy=interval(a),signed=interval(2*a-1))
            results[f"{name}/{level}"] = dict(lag=lag,rows=rows,summary=aggregate)
    return dict(seconds=perf_counter()-start,results=results)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    report = run()
    with args.out.open("x",encoding="utf8",newline="\n") as file:
        json.dump(report,file,separators=(",", ":"),allow_nan=False)
        file.write("\n")

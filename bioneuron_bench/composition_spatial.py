"""CS1 • independent development checks for distribution shifts and geometry."""
import argparse
from collections import Counter
from dataclasses import replace
import json
from pathlib import Path

import numpy as np

from .baselines import REGISTRY
from .engine import interval, seed_pair
from .tasks import generate, Trial


AXES = ("generalization", "reversal", "adaptability", "spatial")


def align(x, mode):
    x = x.copy()
    f, g = x[12:14]
    if g:
        x[:9] *= 2
    if f:
        x[:9] = np.roll(x[:9], -3) if mode == "roll" else -x[:9]
    return x


def composition(stream, mode, data):
    assert mode in ("balanced", "roll")
    rng = np.random.default_rng([421, data])
    flags = np.ones((96,2))
    for label in range(2):
        rows = [i for i,t in enumerate(stream) if t.feedback and not t.score and t.target == label]
        flags[rng.permutation(rows)] = [(0,0),(1,0),(0,1)]*8
    result = []
    for t, (f,g) in zip(stream, flags):
        raw = align(t.x, "original")
        raw[12:14] = f,g
        x = raw.copy()
        if f:
            x[:9] = np.roll(x[:9],3) if mode == "roll" else -x[:9]
        if g:
            x[:9] *= .5
        assert np.array_equal(align(x, mode), raw)
        result.append(replace(t, x=x))
    return result


def spatial(data, level, n):
    rng = np.random.default_rng([422, data, n])
    radius = [0., .04, .08, .12, .12, .18, .15][level-1]
    polarity = int(np.random.default_rng(data).integers(2))
    phase = int(rng.integers(2))
    output = []
    for q in (False, True):
        examples = []
        for group in range(3):
            f,g = (0,0)
            if level == 7:
                f,g = (1,1) if q else ((0,0),(1,0),(0,1))[group]
            image = rng.uniform(-radius, radius, size=(n,n))
            gain = .5 if g or (level == 6 and q) else .65 if level == 5 and group%2 else 1.
            for y in range(n):
                for x in range(n):
                    if n == 4 and x%2 != (phase+group)%2:
                        continue
                    for bit in (0,1):
                        grid = image.copy()
                        if n == 3:
                            grid[y,x] += .8
                            grid[(y+bit)%n,(x+1-bit)%n] += .8
                        else:
                            grid[y,(x+bit)%n] += .8
                            grid[(y+1)%n,(x+1-bit)%n] += .8
                        vec = np.zeros(16 if n == 3 else 18)
                        vec[:n*n] = gain*np.roll(grid,f,axis=0).ravel()
                        vec[-2:] = f,g
                        examples.append(Trial(vec, bit^polarity, q, not q,
                                              "query" if q else "support"))
        for label in (0,1):
            matrix = np.stack([t.x for t in examples if t.target == label])
            if label:
                assert np.array_equal(reference, np.sort(matrix,axis=0))
            else:
                reference = np.sort(matrix,axis=0)
        rng.shuffle(examples)
        output.extend(examples)
    return output


def geometry(x,n):
    i,j = np.argsort(x[:n*n])[-2:]
    a,b = divmod(int(i),n)
    c,d = divmod(int(j),n)
    shape = (abs(a-c), abs(b-d))
    projection = (min(a,c),max(a,c),min(b,d),max(b,d))
    bit = int(a!=c) if n==3 else int((a-c)%n != (b-d)%n)
    return bit, shape, projection, {int(i),int(j)}


def spatial_hits(stream, mode, level):
    n = 4 if mode == "diagonal" else 3
    inputs = [align(t.x,mode) if mode=="original" and level == 7 else t.x for t in stream]
    shapes = [geometry(x,n) for x in inputs]
    p = len(stream)//2
    y = np.array([t.target for t in stream])
    query = y[p:]
    if n == 4:
        for key in (1,2):
            assert Counter(s[key] for s, v in zip(shapes[p:],query) if v) == Counter(
                s[key] for s,v in zip(shapes[p:],query) if not v)
    angle = shapes[0][0] ^ y[0]
    bits = np.array([[i in s[3] for i in range(n*n)] for s in shapes])
    scores = np.sum(bits[:p] == y[:p,None], axis=0)
    k = int(np.argmax(np.maximum(scores,p-scores)))
    support_hits = np.sum((bits[p:,k] ^ (scores[k] < p/2)) == query)
    best = np.sum(bits[p:] == query[:,None], axis=0)
    box = Counter((s[1],int(v)) for s,v in zip(shapes[p:],query))
    return dict(relation=int(sum(s[0]^angle == v for s,v in zip(shapes[p:],query))),
                pixel=int(support_hits), pixel_upper=int(np.maximum(best,p-best).max()),
                box_upper=sum(max(box[key,0],box[key,1]) for key in set(z[0] for z in box)))


def score(stream, axis, mode, level, seed):
    models = {m:REGISTRY[m if m in REGISTRY else "statistical"]()
              for m in ("statistical","frozen","mlp","local_snn","random")}
    compositional = axis != "spatial" and level == 7
    if compositional:
        models["aligned"] = REGISTRY["statistical"]()
    hits = dict.fromkeys(models,0)
    for name, m in models.items():
        m.reset(seed,len(stream[0].x),2)
        for t in stream:
            x = align(t.x,mode) if name=="aligned" else t.x
            pred = m.predict(x)
            if t.score:
                hits[name] += int(pred == t.target)
            if t.feedback and not (t.score and name=="frozen"):
                m.learn(x,t.target)
    if axis == "spatial":
        hits.update(spatial_hits(stream,mode,level))
    elif compositional:
        train = [t for t in stream if not t.score]
        test = [t for t in stream if t.score]
        assert all(t.x[12:14].sum()==2 for t in test)
        assert all(t.x[12:14].sum()<2 for t in train)
        if mode != "original":
            assert set(Counter((t.target,*t.x[12:14]) for t in train).values()) == {8}
        anchor = next(t for t in train if t.x[12:14].sum()==0)
        for j in ((0,4) if axis=="generalization" else (0,)):
            polarity = int(anchor.x[j]>0)^anchor.target
            for inv in (0,1):
                vals = [align(t.x,mode) if inv else t.x for t in test]
                key = ("inverse" if inv else "raw")+str(j)
                hits[key] = sum((int(x[j]>0)^polarity)==t.target for x,t in zip(vals,test))
    return hits


def conditions(axis, level, index):
    data, seed = seed_pair(axis,level,index)
    old = generate(axis,level,data)
    yield "original", old, seed
    if axis == "spatial":
        for n,mode in ((3,"wrapped"),(4,"diagonal")):
            yield mode, spatial(data,level,n), seed
    elif level==7:
        for mode in ("balanced","roll"):
            yield mode, composition(old,mode,data), seed


def run():
    output = {}
    for axis in AXES:
        for level in range(1,8):
            rows, denominators = {}, {}
            for index in range(20):
                for mode, stream, seed in conditions(axis,level,index):
                    result = score(stream, axis, mode, level, seed)
                    rows.setdefault(mode, []).append(result)
                    denominators[mode] = len(stream)//2
            for mode, group in rows.items():
                cells = {}
                for name in group[0]:
                    counts = [r[name] for r in group]
                    a = np.array(counts)/denominators[mode]
                    b = np.array([r[name] for r in rows["original"]])/denominators["original"]
                    cells[name] = dict(hits=counts, accuracy=interval(a),
                                       signed=interval(2*a-1), change=interval(a-b))
                output[f"{axis}/{level}/{mode}"] = dict(n=denominators[mode], cells=cells)
    return output


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    report = run()
    with args.out.open("x", encoding="utf8", newline="\n") as file:
        json.dump(report,file,separators=(",",":"),allow_nan=False)
        file.write("\n")

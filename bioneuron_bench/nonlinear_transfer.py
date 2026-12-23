"""GI2 toy transfer and reversal controls. Only the evaluator sees channel roles."""
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
import psutil

from .engine import interval

NAMES = ("quadratic", "linear", "pairs", "nearest", "majority")
PAIRS = tuple(combinations(range(8),2))
SUBSETS = ("all","agree","disagree","before","after","cube")


def check(ok):
    if not ok:
        raise ValueError("GI2 acceptance failure")


def digest(x):
    return sha256(json.dumps(x,separators=(",",":")).encode()).hexdigest()


def disagreement(x):
    return x[0]*x[1] ^ x[2]*x[3]


def cube(x):
    return x[4]*x[6]*x[7]


def label(x,role,bias):
    return x[2*role]*x[2*role+1] ^ x[4]*x[5] ^ x[6] ^ x[7] ^ bias


def design(index):
    rng = np.random.default_rng([536123,index])
    order = rng.permutation(8).tolist()
    bias = int(rng.integers(2))
    domain = list(product((0,1),repeat=8))
    low = [x for x in domain if sum(x)<=2 and not disagreement(x)]
    extras = [x for x in domain if sum(x)==2 and disagreement(x)]
    both = (1,1,1,1,0,0,0,0)
    high = [x for x in domain if sum(x)>2 and not disagreement(x) and not cube(x) and x!=both]
    rng.shuffle(high)
    common = low+[both]+high[:36]
    position = rng.permutation(74)
    support = [[(common+extra)[k] for k in position] for extra in (high[36:38],extras)]
    taken = set(support[0]+support[1])
    probes = []
    for diff in (0,1):
        for t,n in ((0,56),(1,8)):
            pool = [x for x in domain if x not in taken and disagreement(x)==diff and cube(x)==t]
            rng.shuffle(pool)
            probes.extend(pool[:n])
    rng.shuffle(probes)
    check(len(taken)==76 and len(set(probes))==128 and taken.isdisjoint(probes))
    check(not any(map(cube,taken)) and sum(a!=b for a,b in zip(*support))==2)
    return order,bias,support,probes,(rng.random(128)<.5).tolist()


def features(x):
    a = np.asarray(x,dtype=np.int64)
    pairs = [a[:,i]*a[:,j] for i,j in PAIRS]
    return np.column_stack((np.ones(len(a),dtype=np.int64),a,*pairs))


def quadratic(a,y):
    """Fit the Boolean function from training evaluations, setting free terms to zero."""
    examples = np.column_stack((a,y)).copy()
    pivots = []
    for col in range(a.shape[1]):
        i = len(pivots)
        candidates = np.flatnonzero(examples[i:,col])
        if not len(candidates):
            continue
        j = i+int(candidates[0])
        examples[[i,j]] = examples[[j,i]]
        others = examples[:,col].astype(bool)
        others[i] = False
        examples[others] ^= examples[i]
        pivots.append(col)
    weights = np.zeros(a.shape[1],dtype=np.int64)
    weights[pivots] = examples[:len(pivots),-1]
    check(np.array_equal(a@weights % 2,y))
    return weights,len(pivots)


def fit(x,y,query):
    """Inputs are support bits and labels plus unlabeled query vectors only."""
    a,q = features(x),features(query)
    y = np.asarray(y,dtype=np.int64)
    weights,rank = quadratic(a,y)
    outputs = [q@weights % 2]
    for size in (9,37):
        data = a[:,:size]
        w = np.linalg.solve(data.T@data+np.eye(size),data.T@(2*y-1))
        outputs.append((q[:,:size]@w > 1e-10).astype(int))
    distance = (q[:,None,1:9]!=a[None,:,1:9]).sum(axis=2)
    outputs.append(y[distance.argmin(axis=1)])
    outputs.append(np.full(len(q),int(2*y.sum()>len(y))))
    return np.column_stack(outputs).tolist(),rank


def delayed(predictions,labels,mask,last):
    """Forecast before any delivery due on the current tick."""
    residual = [0]*len(NAMES)
    rows = []
    for tick,guess in enumerate(predictions):
        rows.append([p^r for p,r in zip(guess,residual)]+[last])
        source = tick-3
        if source>=0 and mask[source]:
            last = labels[source]
            residual = [p^last for p in predictions[source]]
    return rows


def count(rows,y,subsets):
    hits = np.asarray(rows)==np.asarray(y)[:,None]
    return [hits[indices].sum(axis=0).tolist() for indices in subsets]


def trial(index):
    order,bias,support,probes,mask = design(index)
    visible = lambda xs: [[x[k] for k in order] for x in xs]
    slots = list(range(128))
    due = [i+3 for i in slots if i+3<128 and mask[i]]
    first = due[0]+1 if due else 128
    check(first<128)
    subsets = [slots,[i for i in slots if not disagreement(probes[i])],
               [i for i in slots if disagreement(probes[i])],
               slots[:first],slots[first:],[i for i in slots if cube(probes[i])]]
    sizes = list(map(len,subsets))
    check(sizes[:3]==[128,64,64] and sizes[5]==16)
    conditions = []
    for identified,train in enumerate(support):
        pair = []
        for role in (0,1):
            y = [label(x,role,bias) for x in train]
            truth = [label(x,role,bias) for x in probes]
            alt = [b^cube(x) for x,b in zip(probes,truth)]
            frozen,rank = fit(visible(train),y,visible(probes))
            check(rank==36+identified)
            cube_hits = count(frozen,alt,subsets)[5][0]
            rows = []
            for flip in (0,1):
                targets = [v^flip for v in truth]
                online = delayed(frozen,targets,mask,y[-1])
                hits = count([a+b for a,b in zip(frozen,online)],targets,subsets)
                if identified:
                    check(hits[4][5]==sizes[4])
                rows.append(dict(hits=hits,ones=[sum(targets[i] for i in ids) for ids in subsets],
                                 target=digest(targets),adaptive=digest(online),
                                 before=digest(online[:first])))
            unflipped = rows[0]["hits"]
            check(unflipped[5][0]+cube_hits==16 and unflipped[1][0]==64)
            check(rows[0]["before"]==rows[1]["before"])
            for a,b in zip(rows[0]["hits"][3],rows[1]["hits"][3]):
                check(a+b==first)
            pair.append(dict(rank=rank,support_ones=sum(y),support=digest(y),
                             frozen=digest(frozen),alt_cube_hits=cube_hits,shifts=rows))
        expected = 128 if identified else 64
        check(sum(p["shifts"][0]["hits"][2][0] for p in pair)==expected)
        if not identified:
            for field in ("support","frozen"):
                check(pair[0][field]==pair[1][field])
        conditions.append(dict(inputs=digest(visible(train)),roles=pair))
    return dict(index=index,query=digest(visible(probes)),mask=digest(mask),
                selected=sum(mask),delivered=len(due),sizes=sizes,conditions=conditions)


def summarize(records):
    # world, condition, role, flip, subset, learner
    hits = np.asarray([[[[f["hits"] for f in r["shifts"]] for r in c["roles"]]
                        for c in row["conditions"]] for row in records])
    n = np.asarray([r["sizes"] for r in records])
    acc = hits.mean(axis=2)/n[:,None,None,:,None]
    primary = interval(acc[:,1,0,2,0]-acc[:,0,0,2,0])
    stats = [[[[interval(2*v-1) for v in sub] for sub in flip] for flip in cond]
             for cond in np.moveaxis(acc,0,-1)]
    return dict(primary=primary,signed=stats)


def run():
    start = perf_counter()
    proc = psutil.Process()
    rows = []
    rss = 0
    for index in range(20):
        rows.append(trial(index))
        rss = max(rss,proc.memory_info().rss)
    report = summarize(rows)
    elapsed = perf_counter()-start
    check(elapsed<120)
    return dict(version="GI2", official=False,bns=None,records=rows,
                conditions=["ambiguous","identified"],subsets=SUBSETS,
                learners=[*NAMES,*["delayed_"+k for k in NAMES],"last_label"],
                summary=report,seconds=elapsed,sampled_rss=max(rss,proc.memory_info().rss),
                energy_j=None,gpu=None)


if __name__ == "__main__":
    report = run()
    with Path(sys.argv[1]).open("x",encoding="utf8",newline="\n") as out:
        json.dump(report,out,separators=(",",":"),allow_nan=False)
        out.write("\n")

"""X3 balanced permutation composition. Development-only, no feedback."""
from collections import Counter, defaultdict
from itertools import permutations
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

OPS = tuple(permutations(range(4)))
FAMILIES = tuple(i for i,op in enumerate(OPS) if op[0]==0)


def cell(w,l,used):
    rng = np.random.default_rng([67319,w,l])
    depth = 2**((l-1)//2)
    rows = []
    starts = rng.permutation(FAMILIES)
    for g in range(6):
        for _ in range(10000):
            ops = rng.integers(24,size=depth).tolist() if depth>1 else [int(starts[g])]
            pivot = int(rng.integers(depth))
            base = OPS[ops[pivot]]
            family = []
            for j in range(4):
                ops[pivot] = OPS.index(tuple((v+j)%4 for v in base))
                family.append(tuple(ops))
            if depth==1 or used.isdisjoint(family):
                break
        else:
            raise ValueError("exhausted group")
        used.update(family)
        slot = int(rng.integers(256))
        noise = rng.integers(-16,17,size=2).tolist()
        for program in family:
            for x in range(4):
                row = (2,slot,x,depth,x,x,*noise,*program,*([-1]*(32-depth)))
                permutation = list(range(4))
                for code in program:
                    permutation = [OPS[code][k] for k in permutation]
                rows.append((row,permutation[x]))
    rng.shuffle(rows)
    return rows


def solve(x):
    y = x[2]
    for i in x[8:8+x[3]]:
        y = OPS[i][y]
    return y


def inverse(x,y):
    for i in reversed(x[8:8+x[3]]):
        y = OPS[i].index(y)
    return y


def features(x):
    return (*x,x[8:],x[:8])


def tables(rows):
    bank = [defaultdict(Counter) for _ in range(42)]
    for x,y in rows:
        for bins,v in zip(bank,features(x)):
            bins[v][y]+=1
    if any(len({c[k] for k in range(4)})!=1 for b in bank for c in b.values()):
        raise ValueError("unbalanced class margins")
    return bank


def run():
    used = set()
    cases = {(w,l):cell(w,l,used) for w in range(5) for l in range(1,13)}
    scores = []
    for (w,l),rows in cases.items():
        tables(rows)
        train = tables(r for i in range(5) if i!=w for r in cases[i,l])
        votes = [0]*42
        blind = positive = flips = 0
        digest = hashlib.sha256()
        for x,y in rows:
            digest.update(np.array(x,dtype="<i2").tobytes())
            blind += y==0
            positive += solve(x)==y
            if inverse(x,y)!=x[2]:
                raise ValueError("inverse failure")
            for a in range(4):
                if a!=x[2] and solve((*x[:2],a,x[3],a,a,*x[6:]))==y:
                    raise ValueError("initial value unnecessary")
            for i in range(8,8+x[3]):
                rotate = OPS.index(tuple((v+1)%4 for v in OPS[x[i]]))
                if solve(x[:i]+(rotate,)+x[i+1:])==y:
                    raise ValueError("insensitive operation")
                flips+=1
            for j,v in enumerate(features(x)):
                freq = train[j].get(v,Counter())
                votes[j]+=int(max(range(4),key=freq.__getitem__)==y)
        if positive!=96 or blind!=24 or set(votes)!={24}:
            raise ValueError("shortcut")
        scores.append(dict(world=w,level=l,n=96,blind=blind,solver=positive,fields=votes,
                           changed=flips,digest=digest.hexdigest()))
    if len(used)!=1224:
        raise ValueError("duplicate program")
    return dict(official=False,bns=None,protocol="X3",unique=len(used),rows=scores)


if __name__=="__main__":
    result = run()
    with Path(sys.argv[1]).open("x",encoding="utf8",newline="\n") as out:
        json.dump(result,out,allow_nan=False,indent=1)
        out.write("\n")

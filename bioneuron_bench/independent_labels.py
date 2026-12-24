"""R4. Independent binary classes with matched conditional online observations."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from statistics import fmean

import numpy as np

from .blind import Blind
from .signed_metrics import whole_world

LEVELS = tuple(range(1,8))
WORLDS = tuple(range(32))


class Perceptron:
    def reset(self,seed,width,classes):
        self.w = np.zeros(width)

    def predict(self,x):
        return int(self.w@x>0.)

    def learn(self,x,y):
        if self.predict(x)!=y:
            self.w += (2*y-1)*x


def field(rng,level,t):
    """Counterfactual rows indexed by latent class. Share all nuisance draws."""
    radius = (0.,.04,.08,.12,.12,.18,.15)[level-1]
    x = np.tile(rng.uniform(-radius,radius,size=16),(2,1))
    query = t>=48
    i = t%48
    x[0,:3] -= .57 if query else .65
    x[1,:3] += .57 if query else .65
    if level==5:
        x[:,15] = (i//8)%2
        x[:,:9] *= 1-.35*x[0,15]
    elif level==6:
        x[:,12:15] = rng.uniform(.2,.8,3)*(-1 if query else 1)
        if query:
            x[:,:9] *= .5
    elif level==7:
        f,g = (1,1) if query else ((0,0),(1,0),(0,1))[i%3]
        x[:,12:14] = f,g
        x[:,:9] *= (-1 if f else 1)*(.5 if g else 1)
    return np.clip(x,-1,1)


def paired(world,level):
    if type(world)!=int or world not in WORLDS or type(level)!=int or level not in LEVELS:
        raise ValueError("invalid world or level")
    noise,shuffle,fair,init = [np.random.default_rng([782407,world,level,i]) for i in range(4)]
    polarity = int(noise.integers(2))
    table = np.array([field(noise,level,t) for t in range(96)])
    y = np.concatenate([shuffle.permutation(np.repeat([0,1],24)) for _ in range(2)])
    labels = dict(balanced=y,independent=fair.integers(0,2,96))
    seed = int(init.integers(2**31))
    return seed,{arm:(table[np.arange(96),bits^polarity],bits) for arm,bits in labels.items()}


def play(factory,seed,x,y):
    x,y = np.asarray(x),np.asarray(y)
    if (y.ndim!=1 or not y.size or y.dtype.kind not in "iu" or
            not np.isin(y,(0,1)).all() or x.shape!=(len(y),16) or
            x.dtype.kind not in "iuf" or not np.isfinite(x).all()):
        raise ValueError("invalid observations or targets")
    model = factory()
    model.reset(seed,16,2)
    counts = np.zeros((2,2),dtype=np.int64)
    events = []
    for t in range(len(y)):
        obs = x[t].copy()
        obs.flags.writeable = False
        p = model.predict(obs)
        if type(p)!=int or p not in (0,1):
            raise ValueError("invalid prediction")
        target = int(y[t])
        counts[target,p] += 1
        events.append(p)
        credit = x[t].copy()
        credit.flags.writeable = False
        model.learn(credit,target)
    sizes = counts.sum(axis=1)
    ba = float(np.mean(counts.diagonal()/sizes)) if sizes.min()>0 else None
    return dict(raw=float(np.trace(counts)/len(y)),balanced=ba,matrix=counts.tolist(),
                predictions=sha256(bytes(events)).hexdigest())


def cell(world,level):
    seed,arms = paired(world,level)
    row = dict(world=world,level=level)
    for arm,(x,y) in arms.items():
        record = sha256(x.astype("<f8").tobytes()+bytes(y.tolist())).hexdigest()
        row[arm] = dict(input=record,positive_pct=100*float(y.mean()),
                        blind=play(Blind,seed,x,y),content=play(Perceptron,seed,x,y))
    return row


def summarize(rows,levels):
    lookup = {(r["world"],r["level"]):r for r in rows}
    if len(lookup)!=len(rows) or set(lookup)!={(i,l) for i in WORLDS for l in LEVELS}:
        raise ValueError("incomplete or duplicate panel")

    def vector(fn):
        return np.array([fmean(fn(lookup[i,l]) for l in levels) for i in WORLDS])

    out = {}
    for arm in ("balanced","independent"):
        out[arm] = dict(prevalence=whole_world(vector(lambda r:r[arm]["positive_pct"])))
        for model in ("blind","content"):
            def metric(key):
                if any(r[arm][model][key] is None for r in rows if r["level"] in levels):
                    return None
                return whole_world(100*vector(lambda r:r[arm][model][key]))
            out[arm][model] = dict(raw=metric("raw"),ba=metric("balanced"))
    for model in ("blind","content"):
        out[model+"_gap"] = whole_world(100*vector(
            lambda r:r["balanced"][model]["raw"]-r["independent"][model]["raw"]))
    out["independent_gain"] = whole_world(100*vector(
        lambda r:r["independent"]["content"]["raw"]-r["independent"]["blind"]["raw"]))
    return out


def report():
    rows = [cell(w,l) for w in WORLDS for l in LEVELS]
    pooled = summarize(rows,LEVELS)
    null = pooled["independent"]["blind"]["raw"]
    checks = dict(blind=47<=null["low"] and null["high"]<=53,
                  gap=pooled["blind_gap"]["low"]>0,
                  content=pooled["independent"]["content"]["raw"]["low"]>80,
                  gain=pooled["independent_gain"]["low"]>20)
    return dict(protocol="R4",official=False,pooled=pooled,checks=checks,
                levels={str(l):summarize(rows,[l]) for l in LEVELS},rows=rows)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    target = parser.parse_args().out
    result = report()
    with target.open("x",encoding="utf8") as file:
        json.dump(result,file,allow_nan=False)

"""Trusted custom KAR adapter and separate supervised connection exercise."""
import argparse
import json
from pathlib import Path
from time import perf_counter
from typing import Protocol

import numpy as np

from .engine import interval
from .kar import Bank, STAGES, world, recode, reasoning, test


class Associator(Protocol):
    """One immutable scalar key at a time. Only the teacher callback releases a bit."""

    def predict(self,key: int) -> int: ...
    def learn(self,key: int,target: int) -> None: ...
    def save(self) -> bytes: ...
    def load(self,state: bytes) -> None: ...


class Readout:
    """Fixed random projection and mistake-driven threshold learning."""

    def __init__(self,seed):
        self.indices = np.arange(28)
        self.features = np.random.default_rng(seed).normal(size=(28,128))/np.sqrt(28)
        self.weights = np.zeros(128)

    def encode(self,key):
        x = 2*((key>>self.indices)&1)-1
        return np.tanh(x@self.features)

    def predict(self,key):
        return int(self.encode(key)@self.weights>0)

    def learn(self,key,target):
        h = self.encode(key)
        self.weights += (target-int(h@self.weights>0))*h

    def save(self):
        return self.features.astype("<f8").tobytes()+self.weights.astype("<f8").tobytes()

    def load(self,state):
        values = np.frombuffer(state,dtype="<f8").reshape(29,128)
        if not np.isfinite(values).all():
            raise ValueError("invalid state")
        self.features[:] = values[:28]
        self.weights[:] = values[-1]


def bit(model,key):
    p = model.predict(int(key))
    if type(p) is not int or p not in (0,1):
        raise ValueError("one integer bit required")
    return p


class Circuit:
    """The supplied relational circuit operates on predicted bits only."""
    evaluate = Bank.evaluate

    def __init__(self,model):
        self.model = model

    def read(self,keys):
        return np.fromiter((bit(self.model,x) for x in keys.flat),
                           count=keys.size,dtype=np.int8).reshape(keys.shape)

def snapshot(factory,init,model):
    raw = model.save()
    if type(raw) is not bytes:
        raise TypeError("snapshot must be bytes")
    restored = factory(init)
    restored.load(raw)
    if restored.save()!=raw:
        raise ValueError("inexact clone")
    return Circuit(restored)


def exercise(factory,*,world_seed,model_seed,supervised):
    if type(supervised) is not bool:
        raise TypeError("explicit teacher flag required")
    model = factory(model_seed)
    keys,y,nearby,distractors,changes = world(world_seed)
    prior = 0

    def teach(xs,bits):
        start = perf_counter()
        answers = np.empty(len(xs),dtype=np.int8)
        for j,x in enumerate(xs):
            answers[j] = bit(model,x)
            if supervised:
                model.learn(int(x),int(bits[j]))
        return answers,perf_counter()-start

    def probe(xs,target):
        return test(snapshot(factory,model_seed,model).read(xs),target)

    for index,n in enumerate(STAGES[:3]):
        new = slice(prior,n)
        current = keys[:n]
        cold = probe(keys[new],y[new])
        if not prior:
            first,t = teach(keys[:30],y[:30])
            first_ten = probe(keys[:10],y[:10])
            rest,t2 = teach(keys[30:n],y[30:n])
            online = np.r_[first,rest]
            t += t2
        else:
            online,t = teach(keys[new],y[new])
        prequential = test(online,y[new])
        a = probe(current,y[:n])
        shadow = snapshot(factory,model_seed,model)
        b = test(shadow.evaluate("B",recode(current)),y[:n])
        reasons = reasoning(shadow,current,y[:n],world_seed,index)
        h0 = probe(keys[10:20],y[10:20])
        _,t1 = teach(nearby[index],distractors[index])
        h = probe(keys[10:20],y[10:20])
        _,t2 = teach(keys[20:30],changes[index])
        y[20:30] = changes[index]
        g = probe(keys[20:30],y[20:30])
        i = probe(keys[:10],y[:10])
        raw = model.save()
        restored = snapshot(factory,model_seed,model)
        p = Circuit(model).read(current)
        recovered = restored.read(current)
        model.load(raw)
        if not np.array_equal(p,recovered) or model.save()!=raw:
            raise ValueError("restoration mismatch")
        yield dict(world_seed=world_seed,model_seed=model_seed,supervised=supervised,n=n,
                   predictions_before_update=prequential,
                   presentations=n+20*(index+1),teacher_calls=(n+20*(index+1)) if supervised else 0,
                   A=a,B=b,G=g,H=h,I=i,J=None,prior_h=h0,immediate=first_ten,cold=cold,
                   reasoning=reasons,clone=test(recovered,y[:n]),state_bytes=len(raw),
                   teaching_s=t+t1+t2,official=False)
        prior = n


def panel(factory):
    runs = []
    for j,init in enumerate([204,753,521,109,408]):
        for arm in (False,True):
            runs.extend(exercise(factory,world_seed=4801+j,model_seed=init,supervised=arm))
    gains = {}
    for n in STAGES[:3]:
        cells = [r for r in runs if r["n"]==n]
        frozen = [r["A"]["accuracy"] for r in cells if not r["supervised"]]
        trained = [r["A"]["accuracy"] for r in cells if r["supervised"]]
        gains[n] = dict(frozen=interval(frozen),trained=interval(trained),
                        gain_pp=interval(100*(np.array(trained)-frozen)))
    return dict(status="development only",official=False,kar=None,runs=runs,summary=gains)


if __name__=="__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out",required=True)
    path = Path(cli.parse_args().out)
    with path.open("x",encoding="utf8") as stream:
        data = panel(Readout)
        json.dump(data,stream,allow_nan=False)
        print(json.dumps(data["summary"],indent=2))

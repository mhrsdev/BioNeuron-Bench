"""R1. Paired development worlds with separated generation and initialization."""
import argparse
from copy import deepcopy
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from .baselines import REGISTRY
from .signed_metrics import signed_binary, paired_pp, whole_world

DIM = 31


@dataclass(frozen=True)
class Materials:
    words: int
    labels: int
    order: int
    view: int
    model: int

    def __post_init__(self):
        values = tuple(vars(self).values())
        if len(set(values))!=5 or any(type(v)!=int or not 0<=v<2**128 for v in values):
            raise ValueError("supply separate nonnegative seed material for each owner")


# Independently specified public examples. This list provides no evaluation secrecy.
PUBLIC = (
    Materials(82215,305102,522086,61907,14903),
    Materials(354765,255916,14828,90603,71592),
    Materials(78809,45612,2304,3225,11793),
    Materials(301954,152702,81126,60086,25655),
    Materials(419730,158308,302754,5814,65722),
)


def designs(seed):
    """Create paired rows [128 anchors, 128 partners] for both manipulations."""
    rng = np.random.default_rng(seed)
    for _ in range(100):
        signs = rng.choice([-1,1],size=(64,DIM))
        anchor = np.concatenate([signs,-signs])
        coordinates = np.array([rng.permutation(DIM) for _ in range(64)])
        result = {}
        for name,distance in (("near",1),("far",15)):
            partner = signs.copy()
            partner[np.arange(64)[:,None],coordinates[:,:distance]] *= -1
            result[name] = np.concatenate([anchor,partner,-partner])
        combined = np.concatenate([result["near"],result["far"][128:]])
        if len(np.unique(combined,axis=0))==len(combined):
            return result
    raise ValueError("construction retries exhausted")

def orientation(seed):
    rng = np.random.default_rng(seed)
    positions = rng.permutation(256).reshape(2,128)
    early = np.arange(128)+128*np.tile(rng.integers(2,size=64),2)
    order = np.empty(256,dtype=int)
    order[positions.min(0)] = early
    order[positions.max(0)] = early^128
    return order,early[rng.permutation(128)]


def rotation(seed):
    q,r = np.linalg.qr(np.random.default_rng(seed).normal(size=(DIM,DIM)))
    return q*np.where(r.diagonal()<0,-1.,1.)


def role_checks(words,early):
    """Single-coordinate and parity classification against the design roles."""
    def inspect(rows):
        classes = np.zeros(256,dtype=int)
        classes[rows] = 1
        probes = np.column_stack([words,np.prod(words,axis=1)])
        agreement = np.mean((probes>0)==classes[:,None],axis=0)
        if not np.all(agreement==.5):
            raise ValueError("role tag detected")
        return dict(features=len(agreement),single_bit_best=float(agreement.max()))
    return dict(construction=inspect(np.arange(128)),earlier=inspect(early))


def _call(m,x):
    sample = np.array(x,copy=True)
    sample.flags.writeable = False
    p = m.predict(sample)
    if type(p) is bool or not isinstance(p,(int,np.integer)) or p not in (0,1):
        raise ValueError("invalid prediction")
    return int(p)


def evaluate(factory,model_seed,observations,labels,order,early,teacher):
    if type(teacher) is not bool:
        raise TypeError("teacher must be a boolean")
    m = factory()
    m.reset(model_seed,DIM,2)

    def examine():
        z = deepcopy(m)
        p = [_call(z,observations[i]) for i in early]
        return dict(predictions=p,**signed_binary(labels[early],p))

    cold = examine()
    online = []
    for slot in order:
        online.append(_call(m,observations[slot]))
        if teacher:
            m.learn(observations[slot].copy(),int(labels[slot]))
    return dict(cold=cold,online=dict(predictions=online,**signed_binary(labels[order],online)),
                after=examine(),teacher=teacher)


def world(material,models):
    raw = designs(material.words)
    order,early = orientation(material.order)
    labels = np.random.default_rng(material.labels).integers(2,size=256)
    q = rotation(material.view)
    rows = []
    for similarity,words in raw.items():
        diagnostic = role_checks(words,early)
        direct = words.astype(float)/np.sqrt(DIM)
        for view,x in (("direct",direct),("rotated",direct@q)):
            stimulus = sha256(x[order].astype("<f8").tobytes()).hexdigest()
            for name,factory in models.items():
                for teach in (False,True):
                    r = evaluate(factory,material.model,x,labels,order,early,teach)
                    rows.append(dict(model=name,similarity=similarity,view=view,stimulus=stimulus,
                                     controls=diagnostic,**r))
    return dict(online_labels=labels[order].tolist(),probe_labels=labels[early].tolist(),
                earlier_positions=np.argsort(order)[early].tolist(),rows=rows)


def contrasts(worlds,name):
    groups = {"near":{},"far":{}}
    for idx,group in enumerate(worlds):
        arms = [r for r in group["rows"] if r["model"]==name]
        if len(arms)!=8:
            raise ValueError("missing or duplicate arm")
        for key in groups:
            points = []
            for view in ("direct","rotated"):
                values = [r for r in arms if r["similarity"]==key and r["view"]==view]
                if (len(values)!=2 or values[0]["teacher"] is not False or
                        values[1]["teacher"] is not True or
                        values[0]["stimulus"]!=values[1]["stimulus"] or
                        values[0]["cold"]!=values[1]["cold"]):
                    raise ValueError("unmatched input, cold start or teacher arm")
                points.append(values[1]["after"]["accuracy"])
            groups[key][idx] = sum(points)/2
    return dict(near=whole_world(list(groups["near"].values())),
                far=whole_world(list(groups["far"].values())),
                contrast_pp=paired_pp(**groups))


def panel(models=None):
    entries = REGISTRY if models is None else models
    if not entries:
        raise ValueError("no adapters")
    worlds = [world(m,entries) for m in PUBLIC]
    return dict(protocol="R1 development",official=False,worlds=worlds,
                effects={name:contrasts(worlds,name) for name in entries})


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",required=True)
    path = Path(parser.parse_args().out)
    with path.open("x",encoding="utf8") as handle:
        result = panel()
        json.dump(result,handle,allow_nan=False)
        print(json.dumps(result["effects"],indent=2))

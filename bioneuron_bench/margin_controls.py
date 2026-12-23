"""Public hard-margin development controls. No participant dependencies."""
import argparse
import json
from pathlib import Path
from time import perf_counter

import numpy as np

from .baselines import Base, Centroid
from .engine import seed_pair, interval
from .tasks import AXES, generate


class Projection(Base):
    representation = "linear"

    def reset(self, seed, input_dim, n_classes):
        if n_classes != 2:
            raise ValueError("binary labels required")
        super().reset(seed, input_dim, n_classes)
        dim = input_dim + 1
        if self.representation == "quadratic":
            dim = dim**2
        if self.representation == "history":
            self.lags = 2**np.arange(8)
            self.buffer = np.zeros((128,input_dim))
            self.cursor = 0
            dim += len(self.lags)*input_dim
        self.w = np.zeros(dim)
        self.phi = np.zeros(dim)
        self.pending = False

    def predict(self, x):
        if self.representation == "quadratic":
            z = np.empty(self.d + 1)
            z[:-1] = x
            z[-1] = 1
            np.multiply.outer(z,z,out=self.phi.reshape(z.size,z.size))
        else:
            self.phi[:self.d] = x
            self.phi[self.d] = 1
            if self.representation == "history":
                self.phi[self.d+1:] = self.buffer[self.cursor-self.lags].ravel()
                self.buffer[self.cursor] = x
                self.cursor = (self.cursor+1)%len(self.buffer)
        self.pending = True
        self.logit = float(self.w @ self.phi)
        return int(self.logit > 0)

    def learn(self, x, y):
        if not self.pending:
            raise ValueError("expected immediate feedback")
        sign = 2*int(y)-1
        loss = 1-sign*self.logit
        if loss > 0:
            self.w += (sign*loss / float(self.phi @ self.phi))*self.phi
        self.pending = False


class Tensor(Projection):
    representation = "quadratic"


class DelayLine(Projection):
    representation = "history"


REFERENCES = {"linear": Projection, "quadratic": Tensor, "history": DelayLine}


def evaluate(axis,level,index):
    data, seed = seed_pair(axis,level,index)
    rng = np.random.default_rng([51372,data])
    stream = generate(axis,level,data)
    models = {"centroid":Centroid()}
    for name, factory in REFERENCES.items():
        for teacher in ("true","none","null"):
            models[name+"_"+teacher] = factory()
    for m in models.values():
        m.reset(seed,16,2)
    hits = dict.fromkeys(models,0)
    scored = feedback = 0
    for t in stream:
        x = t.x.copy()
        x.flags.writeable = False
        predictions = {name:m.predict(x) for name,m in models.items()}
        if t.score:
            scored += 1
            for name,p in predictions.items():
                hits[name] += int(p==t.target)
        if t.feedback:
            feedback += 1
            placebo = int(rng.integers(2))
            for name,m in models.items():
                if name.endswith("_none"):
                    continue
                m.learn(x,placebo if name.endswith("_null") else t.target)
    sizes = {name:m.resources()["state_bytes"] for name,m in models.items()}
    return hits, scored, len(stream), feedback, sizes


def ci(values):
    stats = interval(values)
    return [round(stats[k],9) for k in ("mean","low","high")]


def run():
    start = perf_counter()
    cells = {}
    counts = []
    for axis in AXES[:19]:
        for level in range(1,8):
            rows = [evaluate(axis,level,index) for index in range(20)]
            assert all(row[1:]==rows[0][1:] for row in rows)
            first,n,events,feedback,sizes = rows[0]
            scores = np.array([list(row[0].values()) for row in rows],dtype=float)/n
            counts.append(scores)
            results = {}
            for name,values in zip(first,scores.T):
                results[name] = dict(hits=[r[0][name] for r in rows], raw=ci(values),
                                     signed=ci(2*values-1), delta=ci(values-scores[:,0]))
            cells[f"{axis}/{level}"] = dict(events=events,n=n,feedback=feedback,
                                           results=results)
    scores = np.stack(counts)
    means = {name:dict(raw=ci(a.mean(0)),signed=ci(2*a.mean(0)-1),
                       saturated=int(np.all(a==1,axis=1).sum()))
             for name,a in zip(first,np.moveaxis(scores,-1,0))}
    return dict(seconds=perf_counter()-start, state_bytes=sizes, intervals=["mean","low","high"],
                event_count=20*sum(c["events"] for c in cells.values()),
                scored_count=20*sum(c["n"] for c in cells.values()),
                feedback_count=20*sum(c["feedback"] for c in cells.values()),
                overall=means,cells=cells)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    report = run()
    with args.out.open("x",encoding="utf8",newline="\n") as file:
        json.dump(report,file,separators=(",",":"),allow_nan=False)
        file.write("\n")

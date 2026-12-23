"""CO2 fixed-input development experiment. No labels or extra observations."""
import argparse
import json
import os
from pathlib import Path
import platform
from time import perf_counter_ns as clock

import numpy as np

from .compute_budget import FIXED, MODES, Watch
from .engine import interval


N = 512


class Iteration:
    def __init__(self):
        self.limit = 4
        self.spent = 0

    def predict(self, p, r, gamma, limit, adaptive=False):
        if type(limit) is not int or not 1 <= limit <= 40:
            raise ValueError("out of range")
        self.limit = limit
        try:
            v = np.zeros(8)
            bound = 1/(1-gamma)
            for _ in range(self.limit):
                self.spent += 1
                v = r + gamma * (p @ v)
                bound *= gamma
                certified = abs(v[0]) > bound + 1e-10
                if certified & adaptive:
                    break
            return int(v[0] > 0), bool(certified), bool(v[0] == 0)
        finally:
            self.limit = 4


def direct(p, r, gamma):
    return np.linalg.solve(np.eye(8)-gamma*p, r)


def world(index):
    rng = np.random.default_rng([24107, index])
    hard = rng.random(N) < .5
    p = rng.random((N,8,8))
    p /= p.sum(axis=2, keepdims=True)
    r = rng.uniform(-1,1,(N,8))
    return p, r, np.where(hard, .92, .5), hard


def summary(records, normal):
    cap, steps, pred, hits, cert, tie, ns = records.T
    k = int(steps.sum())
    return dict(n=len(hits), hits=int(hits.sum()), accuracy=float(hits.mean()),
                uncertified=int((cert==0).sum()), ties=int(tie.sum()),
                flips=int((normal[:,2]!=pred).sum()),
                uncertified_errors=int(((cert==0)&(hits==0)).sum()),
                uncertified_at_40=int(((cert==0)&(steps==40)).sum()),
                net_hits=int((hits-normal[:,3]).sum()), iterations=k,
                products=72*k, additions=64*k, mean_steps=float(steps.mean()),
                controller_ops=5*k + 2*len(hits), final_comparisons=len(hits),
                correct_per_1000_steps=float(1000*hits.sum()/k),
                total_ns=int(ns.sum()), p50_95_99_ns=np.percentile(ns,[50,95,99]).tolist())


def panel(index, watch):
    start = clock()
    p, r, gamma, hard = world(index)
    generation = clock()-start
    labels, times = [], []
    residual = 0.
    for i in range(N):
        if i % 128 == 0:
            watch.check()
        t = clock()
        ref = direct(p[i], r[i], gamma[i])
        labels.append(int(ref[0] > 0))
        times.append(clock()-t)
        residual = max(residual, float(abs(r[i]+gamma[i]*(p[i]@ref)-ref).max()))
        assert residual < 1e-10 and abs(ref[0]) > 1e-10 and times[-1] < 10**9
    order = MODES[index:]+MODES[:index]+["yoked"]
    data, timing = {}, {}
    for mode in order:
        ledger = Iteration()
        adaptive = mode == "adaptive"
        schedule_start = clock()
        if mode == "yoked":
            limits = np.roll(data["adaptive"][:,1],1).tolist()
        else:
            limits = [FIXED.get(mode, 40)]*N
        schedule_ns = clock()-schedule_start
        values = np.empty((N,7), dtype="int64")
        t = clock()
        for i in range(N):
            if i % 128 == 0:
                watch.check()
            before = ledger.spent
            start = clock()
            y, cert, tie = ledger.predict(p[i], r[i], gamma[i], limits[i], adaptive)
            elapsed = clock()-start
            steps = ledger.spent-before
            assert elapsed < 10**9 and ledger.limit == 4 and 1 <= steps <= limits[i]
            assert (not cert or y == labels[i]) and (adaptive or steps == limits[i])
            values[i] = (limits[i], steps, y, int(y==labels[i]), cert, tie, elapsed)
        timing[mode] = dict(schedule_ns=schedule_ns, loop_ns=clock()-t)
        data[mode] = values
        assert ledger.spent == int(values[:, 1].sum())
    assert np.array_equal(data["yoked"][:, 1], np.roll(data["adaptive"][:, 1], 1))
    totals = {}
    for mode, values in data.items():
        totals[mode] = {}
        for key, mask in (("all", slice(None)), ("easy", ~hard), ("hard", hard)):
            totals[mode][key] = summary(values[mask], data["normal"][mask])
    reuse = sum(sum(timing[key].values()) for key in ("adaptive", "yoked"))
    return dict(index=index, order=order, generation_ns=generation, input_bytes=p.nbytes+r.nbytes+gamma.nbytes,
                direct_ns=times, residual=residual,
                hard=int(hard.sum()), ones=sum(labels), timing=timing,
                pilot_included_yoked_ns=reuse, summary=totals,
                records={key:v.tolist() for key,v in data.items()})


def run():
    if not __debug__ or any(os.getenv(k+"_NUM_THREADS") != "1" for k in ("MKL","OPENBLAS","OMP")):
        raise RuntimeError("enable assertions and single-thread settings")
    watch = Watch()
    start = clock()
    p, r = np.eye(8), np.ones(8)
    direct(p, r, .5)
    for name in MODES+["yoked"]:
        Iteration().predict(p, r, .5, FIXED.get(name, 40), name=="adaptive")
    warmup = clock()-start
    worlds = [panel(i, watch) for i in range(5)]
    differences = {}
    for group in ("all", "easy", "hard"):
        delta = [w["summary"]["adaptive"][group]["accuracy"] -
                 w["summary"]["yoked"][group]["accuracy"] for w in worlds]
        differences[group] = dict(**interval(delta), minimum=min(delta), maximum=max(delta))
    watch.check()
    return dict(name="CO2", python=platform.python_version(), system=platform.system(),
                numpy=np.__version__, cpu=platform.machine(), energy_j=None, gpu=None,
                warmup_ns=warmup, sampled_peak_bytes=watch.peak,
                elapsed_ns=clock()-watch.start, adaptive_minus_yoked=differences,
                columns=["limit","consumed","prediction","correct","certificate","tie","wall_ns"], worlds=worlds)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    result = run()
    with args.out.open("x", encoding="utf8", newline="\n") as file:
        json.dump(result, file, allow_nan=False, separators=(",", ":"))
        file.write("\n")

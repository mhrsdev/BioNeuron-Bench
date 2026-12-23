"""CO1 development-only paired sequential evidence workload."""
import argparse
import json
import os
from pathlib import Path
import platform
from time import perf_counter_ns as clock

import numpy as np
import psutil

from .engine import interval


FIXED = dict(eco=1, normal=4, boost=8, turbo=20, extreme=40)
MODES = [*FIXED, "adaptive"]
N = 2048


class Budget:
    """A request limit is temporary. Total spend is never rolled back."""

    def __init__(self):
        self.limit = 4
        self.spent = 0

    def predict(self, observations, limit, adaptive=False):
        if type(limit) is not int or not 1 <= limit <= 40:
            raise ValueError("out of range")
        total = 0
        self.limit = limit
        try:
            for i in range(self.limit):
                bit = observations[i]
                self.spent += 1
                total += int(bit)
                if adaptive and abs(total) >= 4:
                    break
            return int(total > 0)
        finally:
            self.limit = 4


def world(index):
    rng = np.random.default_rng([24106, index])
    labels = rng.integers(2, size=N)
    hard = rng.random(N) < .5
    same = rng.random((N, 40)) < np.where(hard, .58, .9)[:, None]
    bits = ((2*labels[:, None]-1)*np.where(same, 1, -1)).astype("int8")
    return bits, hard, labels


def summary(records, normal, adaptive):
    cap, steps, pred, hits, ns = records.T
    additions = int(steps.sum())
    checks = additions if adaptive else 0
    return dict(n=len(hits), hits=int(hits.sum()), accuracy=float(hits.mean()),
                flips=int((normal[:, 2] != pred).sum()),
                net_hits=int((hits-normal[:, 3]).sum()),
                reads=additions, additions=additions, mean_steps=float(steps.mean()),
                controller_abs=checks, controller_comparisons=checks,
                decision_comparisons=len(hits),
                correct_per_1000_additions=float(1000*hits.sum()/additions),
                total_ns=int(ns.sum()), p50_95_99_ns=np.percentile(ns,[50,95,99]).tolist())


class Watch:
    def __init__(self):
        self.start = clock()
        self.process = psutil.Process()
        self.peak = 0
        self.check()

    def check(self):
        self.peak = max(self.peak, self.process.memory_info().rss)
        if self.peak > 384*2**20 or clock()-self.start > 60_000_000_000:
            raise RuntimeError("resource guard")


def panel(index, watch):
    start = clock()
    x, hard, labels = world(index)
    generation = clock() - start
    order = MODES[index:] + MODES[:index] + ["yoked"]
    data, timing = {}, {}
    for mode in order:
        ledger = Budget()
        adaptive = mode == "adaptive"
        schedule_start = clock()
        if mode == "yoked":
            limits = np.roll(data["adaptive"][:, 1], 1).tolist()
        else:
            limits = [FIXED.get(mode, 40)]*N
        schedule_ns = clock() - schedule_start
        values = np.empty((N, 5), dtype="int64")
        t = clock()
        for i in range(N):
            if i % 128 == 0:
                watch.check()
            before = ledger.spent
            start = clock()
            p = ledger.predict(x[i], limits[i], adaptive)
            elapsed = clock() - start
            if elapsed > 10**9:
                raise RuntimeError("request timeout")
            steps = ledger.spent - before
            assert ledger.limit == 4 and 1 <= steps <= limits[i]
            values[i] = (limits[i], steps, p, int(labels[i] == p), elapsed)
        timing[mode] = dict(schedule_ns=schedule_ns, loop_ns=clock()-t)
        data[mode] = values
        assert ledger.spent == int(values[:, 1].sum())
    assert np.array_equal(data["yoked"][:, 1], np.roll(data["adaptive"][:, 1], 1))
    totals = {}
    for mode, values in data.items():
        totals[mode] = {}
        for key, mask in (("all", slice(None)), ("easy", ~hard), ("hard", hard)):
            totals[mode][key] = summary(values[mask], data["normal"][mask], mode=="adaptive")
    reuse = sum(sum(timing[key].values()) for key in ("adaptive", "yoked"))
    return dict(index=index, order=order, generation_ns=generation, input_bytes=x.nbytes,
                hard=int(hard.sum()), ones=int(labels.sum()), timing=timing,
                pilot_included_yoked_ns=reuse, summary=totals,
                records={key:v.tolist() for key,v in data.items()})


def run():
    if not __debug__ or any(os.getenv(k+"_NUM_THREADS") != "1" for k in ("MKL","OPENBLAS","OMP")):
        raise RuntimeError("enable assertions and single-thread settings")
    watch = Watch()
    start = clock()
    for name in MODES+["yoked"]:
        Budget().predict([1]*40, FIXED.get(name, 40), name=="adaptive")
    warmup = clock()-start
    worlds = [panel(i, watch) for i in range(5)]
    differences = {}
    for group in ("all", "easy", "hard"):
        delta = [w["summary"]["adaptive"][group]["accuracy"] -
                 w["summary"]["yoked"][group]["accuracy"] for w in worlds]
        differences[group] = dict(**interval(delta), minimum=min(delta), maximum=max(delta))
    watch.check()
    return dict(name="CO1", python=platform.python_version(), system=platform.system(),
                numpy=np.__version__, cpu=platform.machine(), energy_j=None, gpu=None,
                warmup_ns=warmup, sampled_peak_bytes=watch.peak,
                elapsed_ns=clock()-watch.start, adaptive_minus_yoked=differences,
                columns=["limit","consumed","prediction","correct","wall_ns"], worlds=worlds)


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

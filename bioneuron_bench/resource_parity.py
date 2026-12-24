"""ER1. Matched numerical readout budgets on public synthetic streams."""
import argparse
from hashlib import sha256
from itertools import product
from pathlib import Path
from time import perf_counter_ns

import numpy as np

from .bns13 import canonical, must
from .nec_release import safe_path

WIDTHS = (16, 64, 256, 1024)
TASKS = ("current", "delayed")
TEACHERS = ("real", "sham")
READOUTS = ("spike", "clip")
ARMS = tuple(product(TASKS, TEACHERS, READOUTS))
TRAIN, TEST = 1024, 256


def inputs(world):
    data, rule, fake = [np.random.default_rng([871031, world, k]) for k in (1, 2, 3)]
    x = (2*data.integers(2, size=(TRAIN+TEST+1, 8))-1).astype(float)
    i, j = rule.permutation(8)[:2]
    targets = {"current": x[1:, i]*x[1:, j], "delayed": x[:-1, i]*x[1:, j]}
    sham = 2*fake.integers(2, size=TRAIN)-1
    weights = np.random.default_rng([871032, world]).normal(size=(1024, 8))/np.sqrt(8.)
    return x[1:], targets, sham, weights


class Readout:
    def __init__(self, matrix, kind):
        h = len(matrix)
        must(kind in READOUTS and h in WIDTHS and matrix.shape == (h, 8))
        must(matrix.dtype == np.float64 and np.isfinite(matrix).all())
        self.proj = matrix.copy(order="C")
        self.state, self.weights, self.u, self.spike, self.clip, self.tmp = [
            np.zeros(h, dtype=np.float64) for _ in range(6)]
        self.mask = np.zeros(h, dtype=bool)
        self.feature = self.spike if kind == "spike" else self.clip
        self.scale = .5/h
        self.last = None

    def budget(self):
        h = len(self.weights)
        arrays = (self.proj, self.state, self.weights, self.u, self.spike,
                  self.clip, self.tmp, self.mask)
        must(all(a.flags.owndata for a in arrays) and len(set(map(id, arrays))) == 8)
        persistent = sum(x.nbytes for x in arrays[:3])
        allocated = sum(x.nbytes for x in arrays)
        must(persistent == 80*h and allocated == 113*h)
        return persistent, allocated

    def predict(self, x):
        np.matmul(self.proj, x, out=self.u)
        np.multiply(self.state, .75, out=self.tmp)
        self.u += self.tmp
        np.greater_equal(self.u, 1., out=self.mask)
        np.copyto(self.spike, self.mask)
        np.maximum(self.u, 0., out=self.clip)
        np.minimum(self.clip, 1., out=self.clip)
        self.state[:] = self.u
        self.state[self.mask] = 0.
        self.last = float(self.weights @ self.feature)
        must(np.isfinite(self.last))
        return 1 if self.last >= 0 else -1

    def learn(self, y):
        must(self.last is not None and y in (-1, 1))
        np.multiply(self.feature, (y-self.last)*self.scale, out=self.tmp)
        self.weights += self.tmp
        self.last = None


def trial(x, target, labels, matrix, kind):
    h = len(matrix)
    model = Readout(matrix, kind)
    must(len(x) == len(target) == TRAIN+TEST and len(labels) == TRAIN)
    initial = model.budget()
    hidden, replies = sha256(), bytearray()
    hits = [0, 0]
    zeros = [0, 0]
    empty = [0, 0]
    fires = updates = 0
    start = perf_counter_ns()
    for t, row in enumerate(x):
        p = model.predict(row)
        replies.append(int(p == 1))
        phase = int(t >= TRAIN)
        hits[phase] += int(p == target[t])
        fires += int(model.mask.sum())
        zeros[phase] += model.last == 0
        empty[phase] += not model.feature.any()
        hidden.update(model.spike)
        hidden.update(model.clip)
        if t < TRAIN:
            model.learn(int(labels[t]))
            updates += 1
    elapsed = perf_counter_ns()-start
    must(model.budget() == initial and updates == TRAIN and len(replies) == TRAIN+TEST)
    must(np.isfinite(model.weights).all() and np.isfinite(model.state).all())
    return dict(width=h, hits=hits, zero_drive=zeros, silent_features=empty,
                predictions=len(replies), updates=updates, persistent_bytes=initial[0],
                array_bytes=initial[1], trainable=h, resets=fires,
                firing_rate=fires/(len(x)*h), threshold=h*len(x), clip_comparisons=2*h*len(x),
                macs=h*(10*len(x)+updates), scalar_update_ops=2*updates,
                readout_writes=updates*h, elapsed_ns=elapsed,
                norm=float(np.linalg.norm(model.weights)), hidden=hidden.hexdigest(),
                replies=sha256(replies).hexdigest())


def check(rows):
    must(len(rows) == len(ARMS) and
         {(r["task"], r["teacher"], r["kind"]) for r in rows} == set(ARMS))
    for k in ("width", "hidden", "resets", "persistent_bytes", "array_bytes", "predictions",
              "threshold", "clip_comparisons", "macs", "scalar_update_ops", "trainable",
              "updates", "readout_writes"):
        must(len({row[k] for row in rows}) == 1)


def world(w):
    x, targets, sham, weights = inputs(w)
    rows = []
    for h in WIDTHS:
        batch = []
        for idx in np.random.default_rng([871033, w, h]).permutation(8):
            task, teacher, kind = ARMS[idx]
            target = targets[task]
            labels = sham if teacher == "sham" else target[:TRAIN]
            row = trial(x, target, labels, weights[:h], kind)
            row.update(task=task, teacher=teacher, kind=kind)
            batch.append(row)
        check(batch)
        rows.extend(batch)
    cold = {k: [int((v[:TRAIN] == 1).sum()), int((v[TRAIN:] == 1).sum())]
            for k, v in targets.items()}
    return dict(world=w, cold=cold, rows=rows)


def summarize(worlds):
    must(len(worlds) == 20 and [w["world"] for w in worlds] == list(range(20)))
    ids = np.random.default_rng(871034).integers(20, size=(5000, 20))
    records = [{(r["task"], r["width"], r["teacher"], r["kind"]): r
                for r in w["rows"]} for w in worlds]

    def interval(x):
        return [float(x.mean()), *np.percentile(x[ids].mean(1), [2.5, 97.5]).tolist()]

    def stage(task, h):
        def vector(kind, teacher="real", width=h, index=1):
            return np.array([r[task, width, teacher, kind]["hits"][index]
                             for r in records])/(TEST if index else TRAIN)
        gain = {k: vector(k)-vector(k, "sham") for k in READOUTS}
        result = dict(task=task, width=h, primary=interval(gain["clip"]-gain["spike"]),
                      cold=interval(np.array([w["cold"][task][1] for w in worlds])/TEST))
        for k in READOUTS:
            result[k] = dict(gain=interval(gain[k]))
            for teacher in TEACHERS:
                result[k][teacher] = dict(
                    train=interval(vector(k, teacher, index=0)),
                    test=interval(vector(k, teacher)),
                    versus16=interval(vector(k, teacher)-vector(k, teacher, 16)),
                    median_ns=float(np.median([r[task, h, teacher, k]["elapsed_ns"] for r in records])))
        return result
    return [stage(task, h) for task in TASKS for h in WIDTHS]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    path = parser.parse_args().output
    target = safe_path(path.parent)/path.name
    must(target.suffix == ".json" and not target.exists() and not target.is_symlink())
    worlds = [world(w) for w in range(20)]
    result = dict(version="ER1", official=False, eligible=False, score=None, energy_j=None,
                  worlds=worlds, estimates=summarize(worlds))
    raw = canonical(result)+b"\n"
    with target.open("xb") as out:
        out.write(raw)
    print(sha256(raw).hexdigest())


if __name__ == "__main__":
    main()

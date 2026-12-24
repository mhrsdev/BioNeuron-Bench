"""CL1. Persistent task revision on fresh combinations."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import Struct
from time import perf_counter

import numpy as np

from .api import Unsupported
from .bns13 import canonical, must
from .nec_release import safe_path

ARMS = ("blind", "exact", "family", "frozen", "bounded")
STAGES = ("train", "pre_edit", "pre_other", "revision", "near_direct", "near_edit",
          "near_other", "far_direct", "far_edit", "far_other")
WIRE = Struct("<IBB")
EMPTY = bytes([255])*15


def stream(n, world, change):
    keys, tables, design, order, delayed = [
        np.random.default_rng([851031, n, world, i]) for i in range(1, 6)]
    used, maps, later = set(), set(), []
    for _ in range(n):
        key = int(keys.integers(1, 2**30))
        while key in used:
            key = int(keys.integers(1, 2**30))
        used.add(key)
        vector = tuple(tables.integers(8, size=15).tolist())
        while vector in maps:
            vector = tuple(tables.integers(8, size=15).tolist())
        maps.add(vector)
        edit, other = (design.permutation(7)+1).tolist()[:2]
        cols = (design.permutation(7)+1).tolist()[:3]
        delta = int(design.integers(1, 8))*change

        def event(stage, r, c):
            old = (vector[r]+(vector[c+7] if c else 0)) % 8
            current = (old + delta*(r == edit)) % 8
            before = stage in ("train", "pre_edit", "pre_other", "revision")
            reward = old if stage == "train" else current if stage == "revision" else None
            return (key, r, c), stage, old if before else current, reward, old

        for i in order.permutation(15).tolist():
            yield event("train", i if i < 8 else 0, 0 if i < 8 else i-7)
        for i in order.permutation(2).tolist():
            yield event(STAGES[i+1], (edit, other)[i], cols[0])
        yield event("revision", edit, 0)
        for i in order.permutation(3).tolist():
            yield event(STAGES[i+4], (edit, edit, other)[i], cols[1] if i else 0)
        later.append([event(STAGES[i+7], (edit, edit, other)[i], cols[2] if i else 0)
                      for i in range(3)])
    for i in delayed.permutation(n).tolist():
        for j in delayed.permutation(3).tolist():
            yield later[i][j]


class Reference:
    def __init__(self, mode):
        must(mode in ARMS)
        self.mode = mode
        self.memory = {}
        if mode == "bounded":
            self.memory = {i: (0, bytearray(EMPTY)) for i in range(32)}

    def predict(self, x):
        key, r, c = x
        if self.mode == "blind":
            return 0
        if self.mode == "exact":
            return self.memory.get(x, 0)
        if self.mode == "bounded":
            tag, data = self.memory[key % 32]
            if tag != key:
                return 0
        else:
            data = self.memory.get(key, EMPTY)
        if not r or not c:
            v = data[r if not c else c+7]
            return v if v < 8 else 0
        if max(data[0], data[r], data[c+7]) == 255:
            return 0
        return (data[r]+data[c+7]-data[0]) % 8

    def learn(self, x, y):
        key, r, c = x
        if self.mode == "blind":
            return
        if self.mode == "exact":
            self.memory[x] = y
            return
        if self.mode == "bounded":
            slot = key % 32
            tag, data = self.memory[slot]
            if tag != key:
                data = bytearray(EMPTY)
                self.memory[slot] = key, data
        else:
            data = self.memory.setdefault(key, bytearray(EMPTY))
        i = r if not c else c+7
        data[i] = data[i] if self.mode == "frozen" and data[i] != 255 else y

    def payload_bytes(self):
        return (7 if self.mode == "exact" else 19)*len(self.memory)


def evaluate(factory, n, world, change):
    """Factory receives only a fixed initialization seed, no future events."""
    must(type(n) is int and 1 <= n <= 1000 and type(world) is int and world >= 0)
    must(type(change) is bool)
    try:
        model = factory(17001)
    except Unsupported:
        return dict(status="unsupported", hits=None)
    hits = dict.fromkeys(STAGES, 0)
    stale = {"near_edit": 0, "far_edit": 0}
    inputs, teacher, replies, unseen = [sha256() for _ in range(4)]
    revised, retained, gaps = {}, set(), []
    peak = losses = updates = 0
    for tick, (x, stage, target, feedback, old) in enumerate(stream(n, world, change)):
        inputs.update(WIRE.pack(*x))
        guess = model.predict(x)
        must(type(guess) is int and 0 <= guess < 8)
        replies.update(bytes([guess]))
        hit = guess == target
        hits[stage] += hit
        if x[1] and x[2]:
            unseen.update(bytes([guess]))
        if stage in stale and change:
            stale[stage] += guess == old
        if stage == "revision":
            revised[x[0]] = tick
        if stage == "near_direct" and hit:
            retained.add(x[0])
        if stage == "far_direct":
            gaps.append(tick-revised[x[0]]-1)
            losses += not hit and x[0] in retained
        teacher.update(bytes([255 if feedback is None else feedback]))
        if feedback is not None:
            model.learn(x, feedback)
            updates += 1
        size = model.payload_bytes()
        must(type(size) is int and 0 <= size < 2**53)
        peak = max(peak, size)
    must(tick+1 == n*24 and updates == n*16 and len(gaps) == n)
    return dict(status="tested", hits=hits, old_intrusions=stale if change else None,
                forgotten=losses, eligible_near=len(retained),
                loss_rate=losses/len(retained) if retained else None,
                lag=[min(gaps), sum(gaps), max(gaps)], calls=tick+1, updates=updates,
                peak_payload=peak, inputs=inputs.hexdigest(), teacher=teacher.hexdigest(),
                replies=replies.hexdigest(), unseen=unseen.hexdigest())


def panel(n):
    worlds = []
    for w in range(20):
        runs = {}
        for label, change in (("change", True), ("sham", False)):
            runs[label] = {arm: evaluate(lambda seed: Reference(arm), n, w, change)
                           for arm in ARMS}
            controls = runs[label]
            must(len({r["teacher"] for r in controls.values()}) == 1)
            must(all(controls["family"]["hits"][s] == n for s in STAGES[1:]))
            must(all(controls["exact"]["hits"][t] == n
                     for t in ("revision", "near_direct", "far_direct")))
            must(controls["family"]["peak_payload"] == controls["frozen"]["peak_payload"])
        must(len({r["inputs"] for arm in runs.values() for r in arm.values()}) == 1)
        must(runs["change"]["frozen"]["old_intrusions"]["far_edit"] == n)
        must(runs["change"]["exact"]["unseen"] == runs["sham"]["exact"]["unseen"])
        worlds.append(runs)
    ids = np.random.default_rng([851032, n]).integers(20, size=(5000, 20))

    def interval(v):
        return [float(v.mean()), *np.percentile(v[ids].mean(1), [2.5, 97.5]).tolist()]

    def scores(condition, arm, stage):
        denominator = n*(15 if stage == "train" else 1)
        return np.array([row[condition][arm]["hits"][stage] for row in worlds])/denominator

    def effect(arm):
        return scores("change", arm, "far_edit")-scores("sham", arm, "far_edit")

    result = {c: {arm: {s: interval(scores(c, arm, s)) for s in STAGES}
                  for arm in ARMS} for c in ("change", "sham")}
    return dict(tasks=n, worlds=worlds, accuracy=result,
                primary=interval(effect("family")-effect("frozen")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    target = parser.parse_args().output
    target = safe_path(target.parent)/target.name
    must(target.suffix == ".json" and not target.exists() and not target.is_symlink())
    start = perf_counter()
    result = dict(version="CL1", eligible=False, official=False, score=None, energy_j=None,
                  panels=[panel(n) for n in (10, 100, 1000)], elapsed_s=perf_counter()-start)
    raw = canonical(result)+b"\n"
    with target.open("xb") as handle:
        handle.write(raw)
    print(sha256(raw).hexdigest())


if __name__ == "__main__":
    main()

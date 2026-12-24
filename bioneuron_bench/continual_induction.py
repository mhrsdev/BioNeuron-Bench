"""CL2. Public induction and correction controls, one lifetime per condition."""
import argparse
from hashlib import sha256
from pathlib import Path
from time import perf_counter

import numpy as np

from .api import Unsupported
from .bns13 import canonical, must
from .continual_edit import WIRE
from .nec_release import safe_path

METHODS = ("select", "ignore", "fixed", "bounded", "exact")
PHASES = ("axes", "demo", "first", "prior", "near_direct", "near_edit", "near_other",
          "far_direct", "far_edit", "far_other")
CONDITIONS = ("info_change", "info_sham", "decoy_change", "decoy_sham")
BLANK = bytes([255])*15 + bytes([15])


def alternatives(a, b):
    return tuple((a+b+2*h*(a % 2)*(b % 2)) % 8 for h in range(4))


def stream(n, world, info, change):
    """Evaluator-only generator. Participants receive immutable coordinate triples."""
    key_rng, codes, laws, order, delayed = [
        np.random.default_rng([861031, n, world, i]) for i in range(1, 6)]
    keys, later = set(), []
    for _ in range(n):
        key = int(key_rng.integers(1, 2**30))
        while key in keys:
            key = int(key_rng.integers(1, 2**30))
        keys.add(key)
        a = [0]+(codes.permutation(7)+1).tolist()
        b = [0]+(codes.permutation(7)+1).tolist()
        h = int(laws.integers(4))
        edited, other, support, first = [r for r, x in enumerate(a) if x % 2]
        demo, check, near, far = [c for c, x in enumerate(b) if x % 2]
        if not info:
            demo = next(c for c in range(1, 8) if not b[c] % 2)
        options = alternatives(a[support], b[demo])
        viable = [i for i, y in enumerate(options) if y == options[h]]
        must(len(viable) == (1 if info else 4))

        def event(phase, r, c):
            current = a[first] if change and phase >= 3 and r == edited else a[r]
            before = alternatives(a[r], b[c])
            after = alternatives(current, b[c])
            if phase == 1:
                must(after == options)
            elif r and c:
                must(len(set(after)) == 4 and len({after[j] for j in viable}) == len(viable))
                must((r, c) != (support, demo))
                if r == edited and change:
                    must(all(x != y for x, y in zip(before, after)))
            else:
                must(len(set(before)) == len(set(after)) == 1)
            target = before[h] if phase == 3 else after[h]
            return (key, r, c), phase, target, after[h] if phase < 2 or phase == 3 else None, before[h]

        for k in order.permutation(15).tolist():
            yield event(0, k if k < 8 else 0, 0 if k < 8 else k-7)
        yield event(1, support, demo)
        yield event(2, first, check)
        yield event(3, edited, 0)
        for i in order.permutation(3).tolist():
            yield event(i+4, (edited, edited, other)[i], near if i else 0)
        later.append([event(i+7, (edited, edited, other)[i], far if i else 0)
                      for i in range(3)])
    for task in delayed.permutation(n).tolist():
        for i in delayed.permutation(3).tolist():
            yield later[task][i]


class Selector:
    """Version space with an explicit per-task table or an exact-key foil."""

    def __init__(self, mode):
        must(mode in METHODS)
        self.mode = mode
        self.memory = {}
        if mode == "bounded":
            self.memory = {i: (0, bytearray(BLANK)) for i in range(32)}

    def row(self, key, write):
        if self.mode == "bounded":
            tag, data = self.memory[key % 32]
            if key != tag:
                if not write:
                    return BLANK
                data = bytearray(BLANK)
                self.memory[key % 32] = key, data
            return data
        if write and key not in self.memory:
            self.memory[key] = bytearray(BLANK)
        return self.memory.get(key, BLANK)

    def predict(self, x):
        if self.mode == "exact":
            return self.memory.get(x)
        key, i, j = x
        data = self.row(key, False)
        if not i or not j:
            v = data[i if not j else j+7]
            return v if v < 8 else None
        a, b = data[i], data[j+7]
        if a == 255 or b == 255:
            return None
        mask = 1 if self.mode == "fixed" else data[15]
        partial = (a+b) % 8
        if not (a & b & 1):
            return partial
        return None if mask.bit_count() != 1 else (partial+2*(mask.bit_length()-1)) % 8

    def learn(self, x, y):
        if self.mode == "exact":
            self.memory[x] = y
            return
        key, i, j = x
        data = self.row(key, True)
        if not i or not j:
            k = i if not j else j+7
            data[k] = data[k] if self.mode == "ignore" and data[k] < 8 else y
        elif self.mode != "fixed":
            a, b = data[i], data[j+7]
            delta = (y-a-b) % 8
            must(a < 8 and b < 8 and delta % 2 == 0)
            if a & b & 1:
                data[15] &= 1 << (delta//2)
            else:
                must(delta == 0)
            must(data[15] != 0)

    def payload_bytes(self):
        return len(self.memory)*(7 if self.mode == "exact" else 20)


def evaluate(factory, n, world, info, change):
    """Trusted local factory. None means abstention on a scheduled decision."""
    must(type(n) is int and 1 <= n <= 1000 and type(world) is int and world >= 0)
    must(type(info) is type(change) is bool)
    try:
        model = factory(17002)
    except Unsupported:
        return dict(status="unsupported")
    receipts = sha256()
    actions = bytearray()
    first = bytearray()
    correct = [0]*10
    answered = [0]*10
    revised = set()
    stale = lost = peak = updates = 0
    for x, phase, target, teach, prior in stream(n, world, info, change):
        guess = model.predict(x)
        must(guess is None or type(guess) is int and 0 <= guess < 8)
        actions.append(255 if guess is None else guess)
        if phase <= 3:
            first.append(actions[-1])
        correct[phase] += guess == target
        answered[phase] += guess is not None
        if phase == 4 and guess == target:
            revised.add(x[0])
        if phase == 7 and x[0] in revised:
            lost += guess != target
        if phase == 8 and change:
            stale += guess == prior
        receipts.update(WIRE.pack(*x))
        receipts.update(bytes([255 if teach is None else teach]))
        if teach is not None:
            model.learn(x, teach)
            updates += 1
        size = model.payload_bytes()
        must(type(size) is int and 0 <= size < 2**53)
        peak = max(peak, size)
    must(len(actions) == 24*n and updates == 17*n)
    return dict(status="tested", visible=receipts.hexdigest(), replies=sha256(actions).hexdigest(),
                pre=sha256(first).hexdigest(), correct=correct, answered=answered,
                stale=stale if change else None, lost=lost, eligible_near=len(revised),
                peak_payload=peak, calls=len(actions), updates=updates)


def check(rows, n):
    for condition, arms in rows.items():
        must(len({r["visible"] for r in arms.values()}) == 1)
        answerable = condition.startswith("info")
        changed = condition.endswith("change")
        for idx in (2, 5, 6, 8, 9):
            must(arms["exact"]["answered"][idx] == 0)
            expected = n if answerable else 0
            must(arms["select"]["answered"][idx] == arms["select"]["correct"][idx] == expected)
        for idx in (3, 4, 7):
            must(arms["select"]["correct"][idx] == arms["exact"]["correct"][idx] == n)
        if answerable and changed:
            must(arms["ignore"]["stale"] == n)
        for method in METHODS:
            must(arms[method]["pre"] == rows[condition.split("_")[0]+"_sham"][method]["pre"])


def panel(n):
    worlds = []
    for w in range(20):
        rows = {c: {mode: evaluate(lambda seed: Selector(mode), n, w,
                                   c.startswith("info"), c.endswith("change"))
                    for mode in METHODS} for c in CONDITIONS}
        check(rows, n)
        worlds.append(rows)
    ids = np.random.default_rng([861032, n]).integers(20, size=(5000, 20))

    def interval(v):
        return [float(v.mean()), *np.percentile(v[ids].mean(1), [2.5, 97.5]).tolist()]

    def rate(c, mode, idx):
        return np.array([w[c][mode]["correct"][idx] for w in worlds])/n

    def first(mode):
        return sum(rate("info_"+arm, mode, 2)-rate("decoy_"+arm, mode, 2)
                   for arm in ("change", "sham"))/2

    def far(mode):
        return rate("info_change", mode, 8)-rate("info_sham", mode, 8)

    def one(c, mode):
        r = [w[c][mode] for w in worlds]
        counts = []
        for i in range(10):
            hits = sum(x["correct"][i] for x in r)
            answers = sum(x["answered"][i] for x in r)
            total = (15 if i == 0 else 1)*n*20
            counts.append([hits/total, answers/total, hits/answers if answers else None])
        return dict(rates=counts, far=interval(rate(c, mode, 8)))

    return dict(tasks=n, worlds=worlds, primary=interval(first("select")-first("fixed")),
                secondary=interval(far("select")-far("ignore")),
                stats={c: {m: one(c, m) for m in METHODS} for c in CONDITIONS})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    target = parser.parse_args().output
    target = safe_path(target.parent)/target.name
    must(target.suffix == ".json" and not target.exists() and not target.is_symlink())
    start = perf_counter()
    result = dict(version="CL2", eligible=False, official=False, score=None, energy_j=None,
                  phases=PHASES, panels=[panel(n) for n in (10, 100, 1000)],
                  elapsed_s=perf_counter()-start)
    raw = canonical(result)+b"\n"
    with target.open("xb") as handle:
        handle.write(raw)
    print(sha256(raw).hexdigest())


if __name__ == "__main__":
    main()

"""CR1, a development-only causal identifiability experiment on binary pairs."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
import time

import psutil

ARMS = ("solve", "zero", "random", "passive", "one", "reuse", "shift", "copy")
DRAWS = tuple(product(range(5), repeat=5))


def require(value):
    if not value:
        raise ValueError("CR1 invariant failed")


def wire(obj):
    return (json.dumps(obj, separators=(",", ":"), sort_keys=True)+"\n").encode("ascii")


def code(bits):
    a, b = bits
    return 2*a + b


def replace(before, source, side):
    """Execute the pair equations with one side clamped to the opposite bit."""
    after = list(before)
    after[side] = 1 - before[side]
    if source == side:
        sign = before[0] ^ before[1]
        after[1-side] = after[side] ^ sign
    return tuple(after)


def task(rng, level):
    n = 2*level
    roots = []
    support = []
    current = []
    for address in range(n):
        root, sign, side, b, u = (rng.randrange(2) for _ in range(5))
        roots.append(root)
        support.append((address, side, (b, b ^ sign)))
        current.append((address, (u, u ^ sign)))
    a, b = rng.sample(range(n), 2)
    request = tuple((i, 1-support[i][1]) for i in (a, b))
    rng.shuffle(support)
    rng.shuffle(current)
    return tuple(support), tuple(current), request, tuple(roots)


def expose(scene, orientations=None):
    support, current, request, roots = scene
    # Only the evaluator calls this method. No hidden arrays escape in the view.
    graph = list(roots)
    if orientations is not None:
        for (i, _), side in zip(request, orientations):
            graph[i] = side
    calibration = tuple((i, side, xy, replace(xy, graph[i], side))
                        for i, side, xy in support)
    context = dict(current)
    target = code(replace(context[i], graph[i], side)[1-side] for i, side in request)
    return (calibration, current, request), target


def masked(view, retained):
    calibration, current, request = view
    ids = {i for i, _ in request[:retained]}
    return (tuple((i, side, xy, after if i in ids else None)
                  for i, side, xy, after in calibration), current, request)


def infer(view, mode="solve"):
    calibration, current, request = view
    table = {i:(side, before, after) for i, side, before, after in calibration}
    context = dict(current)
    output = []
    for i, side in request:
        j = (i+1) % len(table) if mode == "shift" else i
        arm, before, after = table[j]
        initial = context[i][1-side]
        if mode == "copy":
            answer = before[1-side]
        elif after is None:
            answer = initial
        else:
            moved = int(before[1-arm] != after[1-arm])
            # With just one causal edge, the manipulated endpoint was the
            # source precisely if its partner moved.
            if mode == "shift":
                answer = initial ^ (1-moved)
            elif mode == "reuse":
                answer = initial ^ moved
            else:
                cause = arm if moved else 1-arm
                answer = initial ^ int(cause == side)
        output.append(answer)
    return code(output)


def controls(view, random_control):
    observe = masked(view, 0)
    return (infer(view), 0, random_control.randrange(4), infer(observe),
            infer(masked(view, 1)), infer(view, "reuse"), infer(view, "shift"),
            infer(observe, "copy"))


def siblings(scene):
    """Per-template identifiability, quarantined from scored calls."""
    passive, first, labels = set(), Counter(), set()
    hits = [0, 0, 0]
    for roots in product(range(2), repeat=2):
        view, label = expose(scene, roots)
        empty, one = masked(view, 0), masked(view, 1)
        passive.add(empty)
        first[one] += 1
        labels.add(label)
        for j, visible in enumerate((empty, one, view)):
            hits[j] += infer(visible) == label
    require(len(passive)==1 and sorted(first.values())==[2,2])
    require(labels==set(range(4)) and hits==[1,2,4])
    return hits


def cell(level, world, count=1000):
    seed = 631900 + 100*world + level
    rng, blind = Random(seed), Random(seed+100000)
    inputs, decisions = sha256(), sha256()
    matrices = {arm:[[0]*4 for _ in range(4)] for arm in ARMS}
    checks = [0, 0, 0]
    for _ in range(count):
        scene = task(rng, level)
        view, label = expose(scene)
        responses = controls(view, blind)
        inputs.update(wire(view))
        decisions.update(wire((label, responses)))
        for arm, answer in zip(ARMS, responses):
            matrices[arm][label][answer] += 1
        checks = [x+y for x, y in zip(checks, siblings(scene))]
    correct = {k:sum(m[i][i] for i in range(4)) for k,m in matrices.items()}
    require(correct["solve"]==count and correct["reuse"]==0)
    return dict(world=world, level=level, seed=seed, n=count, pairs=2*level,
                inputs=inputs.hexdigest(), decisions=decisions.hexdigest(),
                sibling_hits=checks, confusion=matrices, correct=correct)


def interval(values):
    values = tuple(values)
    require(len(values)==5)
    resamples = sorted(sum(values[i] for i in draw)/5 for draw in DRAWS)
    return [sum(values)/5, resamples[78], resamples[3046]]


def panel():
    rows, stats = [], []
    for level in range(1, 13):
        cells = [cell(level, i) for i in range(5)]
        rows.extend(cells)
        for arm in ARMS:
            rates = [c["correct"][arm]/c["n"] for c in cells]
            stats.append(dict(level=level, arm=arm, accuracy=interval(rates),
                              signed=interval((4*x-1)/3 for x in rates),
                              deficit=interval(c["correct"]["solve"]/c["n"]-r
                                               for c,r in zip(cells,rates))))
    return dict(version="CR1", official=False, eligible=False, score=None,
                arms=ARMS, sibling_order=["passive","one","solve"], rows=rows,
                levels=stats, statistics=["mean","lower","upper"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists() or args.output.is_symlink() or args.output.suffix != ".json":
        parser.error("Use a fresh .json file")
    start, cpu = time.perf_counter(), time.process_time()
    raw = wire(panel())
    with args.output.open("xb") as f:
        f.write(raw)
    memory = psutil.Process().memory_info()
    print(wire(dict(sha256=sha256(raw).hexdigest(), wall_s=time.perf_counter()-start,
                    cpu_s=time.process_time()-cpu, peak_wset_bytes=getattr(memory,"peak_wset",None),
                    joules=None, official=False)).decode().strip())


if __name__=="__main__":
    main()

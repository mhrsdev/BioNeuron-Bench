"""NS3 independent development diagnostic. See docs/NEC_MATCHING.md."""
import argparse
from collections import Counter
from functools import lru_cache
import hashlib
from itertools import permutations, product
import json
import time

import numpy as np
import psutil

from .engine import interval


OBJECTS = tuple(range(8))
BITS = tuple(product(range(2), repeat=3))
ORDERS = tuple(permutations(range(3)))
NAMES = ("opcode", "bytes", "arity", "a", "b", "c", "ab", "ac", "bc",
         "ordered", "bag", "family", "tick", "tick8", "rank", "rank_parity",
         "flat_parity", "sum_parity", "list_parities", "perm_parities",
         "occurrences", "union", "patterns")


def check(valid):
    if not valid:
        raise ValueError("NS3 evidence gate failed")


def family(lists):
    masks = [sum(1 << x for x in row) for row in lists]
    return tuple(sorted(min(i, 255-i) for i in masks))


def result(bits, toggle):
    a, b, c = bits
    return tuple(x ^ (d & c) for d, x in zip(toggle, (a, b, a ^ b)))


def make_lists(frame, toggle, wanted):
    rows = [[], [], []]
    for obj, bits in zip(frame, BITS):
        for k, v in enumerate(result(bits, toggle)):
            if v == wanted[k]:
                rows[k].append(obj)
    return tuple(tuple(sorted(r)) for r in rows)


def answer(frame, toggle, wanted):
    p, q, r = wanted
    odd = sum(toggle) % 2
    out = []
    for c in (0, 1):
        if (odd & c) == (p ^ q ^ r):
            a, b = p ^ (toggle[0] & c), q ^ (toggle[1] & c)
            out.append(frame[4*a + 2*b + c])
    return tuple(sorted(out))


def allocate():
    frames = list(permutations(OBJECTS))
    np.random.default_rng(81630).shuffle(frames)
    selected, used = [], set()
    for frame in frames:
        groups = {family(make_lists(frame, t, (0, 0, 0))) for t in BITS}
        check(len(groups) == 8)
        if used.isdisjoint(groups):
            selected.append(frame)
            used.update(groups)
            if len(selected) == 12:
                return selected
    raise ValueError("insufficient disjoint blocks")


def decode(wire):
    op, args = json.loads(wire)
    check(op == "pick" and len(args) == 3)
    for row in args:
        check(len(row) == 4 and all(type(i) is int and i in OBJECTS for i in row)
              and sorted(set(row)) == row)
    return tuple(map(tuple, args))


def solve(wire):
    lists = decode(wire)
    for a, b in ((0, 1), (0, 2), (1, 2)):
        check(sum(i in lists[a] and i in lists[b] for i in OBJECTS) == 2)
    return tuple(i for i in OBJECTS if all(i in row for row in lists))


def parity(seq):
    return sum(a > b for i, a in enumerate(seq) for b in seq[i+1:]) % 2


@lru_cache(maxsize=8192)
def visible(wire):
    args = decode(wire)
    a, b, c = args
    order = tuple(sorted(range(3), key=args.__getitem__))
    flat = a + b + c
    bits = tuple(sum(row) % 2 for row in args)
    perms = tuple(parity(row + tuple(x for x in OBJECTS if x not in row)) for row in args)
    counts = tuple(sorted(flat.count(i) for i in OBJECTS))
    patterns = len({tuple(x in row for row in args) for x in OBJECTS})
    return ("pick", len(wire), len(args), a, b, c, (a,b), (a,c), (b,c), args,
            tuple(sorted(args)), family(args), order, parity(order), parity(flat),
            sum(flat) % 2, bits, perms, counts, len(set(flat)), patterns)


def features(wire, tick):
    fields = visible(wire)
    return fields[:12] + (tick, tick % 8) + fields[12:]


def validate(cases):
    for wire,target in cases:
        check(target==solve(wire))
    n = len(cases) // 384
    check(n > 0 and len(set(w for w, _ in cases)) == 384*n)
    check(Counter(len(y) for _, y in cases) == {0:96*n, 1:192*n, 2:96*n})
    check(Counter(y[0] for _, y in cases if len(y) == 1) == dict.fromkeys(OBJECTS, 24*n))
    check(len({len(w) for w, _ in cases}) == 1)
    for j in range(3, 9):
        counts = [Counter() for _ in range(3)]
        for w, y in cases:
            counts[len(y)][visible(w)[j]] += 1
        zero, one, two = counts
        check(zero == two and zero + two == one)


def block(frame):
    check(tuple(sorted(frame)) == OBJECTS)
    cases = []
    for t in BITS:
        for allowed in BITS:
            rows = make_lists(frame, t, allowed)
            target = answer(frame, t, allowed)
            for order in ORDERS:
                args = tuple(rows[j] for j in order)
                wire = json.dumps(["pick", args], separators=(",", ":")).encode("ascii")
                check(solve(wire) == target)
                cases.append((wire, target))
    validate(cases)
    return cases


def stats(prediction, lengths, inverse):
    check(prediction.ndim==lengths.ndim==inverse.ndim==1)
    check(prediction.size==lengths.size==inverse.size and inverse.size>0 and inverse.size%384==0)
    check(prediction.dtype.kind=="b" and lengths.dtype.kind in "iu" and inverse.dtype.kind in "iu")
    check(np.array_equal(np.arange(inverse.size),np.sort(inverse)))
    check(np.isin(lengths,[0,1,2]).all())
    accepted = int((~prediction[lengths == 1]).sum())
    zero = int(prediction[lengths == 0].sum())
    two = int(prediction[lengths == 2].sum())
    correct = (prediction == (lengths != 1))[inverse].reshape(-1, 2, 2, 2, 8, 6)
    paired = sum(int(correct.all(axis=j).sum()) for j in (1, 2, 3))
    n = len(lengths)
    ba = (accepted + zero + two) / n
    return dict(accepted_one=accepted, rejected_zero=zero, rejected_two=two,
                correct_pairs=paired, both=paired/(n*3//2), ba=ba, signed=2*ba-1,
                specificity=2*accepted/n, sensitivity_zero=4*zero/n, sensitivity_two=4*two/n)


def run():
    start = time.perf_counter()
    process = psutil.Process()
    frames = allocate()
    blocks = [block(f) for f in frames]
    check(len({w for cases in blocks for w, _ in cases}) == 12 * 384)
    check(len({family(decode(w)) for cases in blocks for w, _ in cases}) == 12 * 8)
    peak = process.memory_info().rss
    rules = {key: Counter() for key in NAMES}
    results, manifests = [], []
    for index in range(80, 120):
        test = index >= 100
        rng = np.random.default_rng([81630, index])
        ids = rng.choice(np.arange(int(test), 12, 2), 4, replace=False).tolist()
        cases = [case for j in ids for case in blocks[j]]
        validate(cases)
        order = rng.permutation(len(cases))
        wires, targets = zip(*(cases[i] for i in order))
        digest = hashlib.sha256(b"".join(wires)).hexdigest()
        manifests.append(dict(world=index, ids=ids, sha256=digest))
        columns = dict(zip(NAMES, zip(*(features(w, i) for i, w in enumerate(wires)))))
        sizes = np.array(list(map(len, targets)))
        if not test:
            updates = np.where(sizes == 1, -1, 1).tolist()
            for name, keys in columns.items():
                for k, update in zip(keys, updates):
                    rules[name][k] += update
        else:
            for k in ("ordered", "bag", "family"):
                check(set(columns[k]).isdisjoint(rules[k]))
            solved = [solve(w) for w in wires]
            check(tuple(solved) == targets)
            outputs = {"solver": np.array([len(s) != 1 for s in solved])}
            for name, keys in columns.items():
                outputs[name] = np.array([rules[name][k] > 0 for k in keys])
            inverse = order.argsort()
            row = {name: stats(p, sizes, inverse) for name, p in outputs.items()}
            check(row["solver"]["both"] == 1 and all(row[k]["ba"] == .5 for k in NAMES[:12]))
            results.append(dict(world=index, results=row))
        peak = max(peak, process.memory_info().rss)
        check(peak < 512 * 2**20 and time.perf_counter() - start < 180)
    summary = {}
    for name in (*NAMES, "solver"):
        summary[name] = {key: interval([r["results"][name][key] for r in results])
                         for key in ("ba", "signed", "both", "specificity",
                                     "sensitivity_zero", "sensitivity_two")}
    flags = [k for k in NAMES if not .45 < summary[k]["ba"]["mean"] < .55]
    return dict(study="NS3", frames=frames, exposure=manifests, worlds=results,
                slots={k: len(rule) for k, rule in rules.items()}, summary=summary,
                flags=flags, seconds=time.perf_counter()-start, sampled_peak_bytes=peak,
                joules=None, per_world=dict(unique=768, zero=384, two=384, edges=2304))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    evidence = run()
    with open(args.out, "x", encoding="utf8", newline="\n") as file:
        json.dump(evidence, file, sort_keys=True, separators=(",", ":"), allow_nan=False)
        file.write("\n")

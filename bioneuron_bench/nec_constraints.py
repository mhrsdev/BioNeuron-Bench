"""NS2 public, fixed-width constraint diagnostic. See docs/NEC_CONSTRAINTS.md."""
import argparse
from collections import Counter
import hashlib
from itertools import permutations, product
import json
import time

import numpy as np
import psutil

from .engine import interval


REL = tuple(permutations(range(4)))
TABLE = np.array(REL)
BADGES = np.array(list(product(range(4), repeat=3))).T
FIX = [tuple(i for i in range(4) if r[i] == i) for r in REL]
ODD = [sum(r[i] > r[j] for i in range(4) for j in range(i+1, 4)) % 2 for r in REL]
NAMES = ("opcode", "bytes", "arity", "p", "q", "r", "pq", "pr", "qr", "order",
         "bag", "ordered", "fixed", "parity", "tick", "tick_mod8")


def require(ok):
    if not ok:
        raise ValueError("NS2 evidence gate failed")


def select_maps(split, rng):
    unique = [[i for i, f in enumerate(FIX) if f == (color,)][split] for color in range(4)]
    for odd in (1, 0):
        pool = [i for i, f in enumerate(FIX) if not f and ODD[i] == odd][split::2]
        unique.append(int(rng.choice(pool)))
    two = [i for i, f in enumerate(FIX) if len(f) == 2][split::2]
    return unique + rng.choice(two, 2, replace=False).tolist()


def construct(t):
    # Rows in (p,q) order. Solver never receives this order or t.
    p = np.repeat(np.arange(24), 24)
    q = np.tile(np.arange(24), 24)
    chain = TABLE[q[:, None], TABLE[p]]
    closing = TABLE[t][chain.argsort(axis=1)]
    r = [REL.index(tuple(row)) for row in closing]
    truth = np.zeros((576, 64), dtype=bool)
    for color in FIX[t]:
        index = 16 * color + 4 * TABLE[p, color] + chain[:, color]
        truth[np.arange(576), index] = True
    return np.column_stack((p, q, r)) + 10, truth


def solve(codes):
    """Return all satisfying assignments in lexical order, using visible codes only."""
    require(codes.ndim == 2 and codes.shape[1] == 3 and codes.dtype.kind in "iu"
            and codes.min() >= 10 and codes.max() <= 33)
    a, b, c = BADGES
    p, q, r = codes.T - 10
    first = TABLE[p[:, None], a] == b
    second = TABLE[q[:, None], b] == c
    last = TABLE[r[:, None], c] == a
    for omitted in (first & second, first & last, second & last):
        require((omitted.sum(axis=1) == 4).all())
    return first & second & last


def marginals(rows, multiplicity):
    require(rows.shape == (576 * multiplicity, 3))
    for axis in range(3):
        counts = np.bincount(rows[:, axis]-10, minlength=24)
        require((counts == 24 * multiplicity).all())
        pair = 24 * (rows[:, axis]-10) + rows[:, (axis+1) % 3]-10
        require((np.bincount(pair, minlength=576) == multiplicity).all())


def features(obs, tick):
    opcode, codes = json.loads(obs)
    p, q, r = codes
    rank = tuple((x > y) - (x < y) for x, y in ((p,q), (p,r), (q,r)))
    fixed = tuple(len(FIX[x-10]) for x in codes)
    parity = sum(ODD[x-10] for x in codes) % 2
    return (opcode, len(obs), len(codes), p, q, r, (p,q), (p,r), (q,r), rank,
            tuple(sorted(codes)), tuple(codes), fixed, parity, tick, tick % 8)


def world(index):
    rng = np.random.default_rng([61040, index])
    ids = select_maps(int(index >= 60), rng)
    rows, truth = map(np.vstack, zip(*(construct(t) for t in ids)))
    require(np.unique(rows, axis=0).shape == (4608, 3))
    require((rows[:, :2].reshape(8, 576, 2) == rows[:576, :2]).all())
    order = rng.permutation(len(rows))
    rows, truth = rows[order], truth[order]
    wire = [json.dumps(["cycle", row], separators=(",", ":")).encode("ascii")
            for row in rows.tolist()]
    cols = dict(zip(NAMES, zip(*(features(w, tick) for tick, w in enumerate(wire)))))
    require(set(cols["opcode"]) == {"cycle"} and set(cols["bytes"]) == {20}
            and set(cols["arity"]) == {3})
    proof = solve(np.asarray(cols["ordered"]))
    require(np.array_equal(proof, truth))
    counts = truth.sum(axis=1)
    for n, multiplicity in enumerate((2, 4, 2)):
        marginals(rows[counts == n], multiplicity)
    return cols, counts, order.argsort(), proof.sum(1) != 1, hashlib.sha256(b"".join(wire)).hexdigest()


def stats(pred, counts, inverse):
    unique = int((~pred[counts == 1]).sum())
    inconsistent = int(pred[counts == 0].sum())
    insufficient = int(pred[counts == 2].sum())
    correct = (pred == (counts != 1))[inverse].reshape(8, 576)
    paired = int((correct[:4].sum(0) * correct[4:].sum(0)).sum())
    ba = (unique + inconsistent + insufficient) / 4608
    return dict(unique=unique, inconsistent=inconsistent, two=insufficient, paired=paired,
                specificity=unique/2304, sensitivity_zero=inconsistent/1152,
                sensitivity_two=insufficient/1152, ba=ba, signed=2*ba-1, both=paired/9216)


def run():
    start = time.perf_counter()
    process = psutil.Process()
    peak = 0
    rules = {k: Counter() for k in NAMES}
    observations = {}
    evidence = []
    test_seen = set()
    for i in range(40, 80):
        cols, counts, inverse, positive, digest = world(i)
        observations[i] = digest
        if i < 60:
            for name, keys in cols.items():
                rule = rules[name]
                for key, y in zip(keys, (counts != 1).tolist()):
                    rule[key] += 1 if y else -1
        else:
            require(test_seen.isdisjoint(rules["ordered"]))
            require(not any(k in rules["ordered"] for k in cols["ordered"]))
            test_seen.update(cols["ordered"])
            decisions = {"solver": positive}
            for name, keys in cols.items():
                decisions[name] = np.array([rules[name][k] > 0 for k in keys])
            row = {k: stats(p, counts, inverse) for k, p in decisions.items()}
            require(row["solver"]["both"] == 1)
            require(all(row[n]["ba"] == .5 for n in NAMES[:9]))
            evidence.append(dict(world=i, results=row))
        peak = max(peak, process.memory_info().rss)
        require(peak <= 512 * 2**20 and time.perf_counter() - start < 180)
    summary = {}
    for name in (*NAMES, "solver"):
        summary[name] = {m: interval([r["results"][name][m] for r in evidence])
                         for m in ("specificity", "sensitivity_zero", "sensitivity_two",
                                   "ba", "signed", "both")}
    flags = [n for n in NAMES if not .45 < summary[n]["ba"]["mean"] < .55]
    return dict(study="NS2", per_world=dict(unique=2304, inconsistent=1152, two=1152,
                                          both_pairs=9216),
                fitted_slots={k: len(v) for k, v in rules.items()}, distinct_check=len(test_seen),
                wire_sha256=observations, worlds=evidence, summary=summary, flags=flags,
                seconds=time.perf_counter()-start, sampled_peak_bytes=peak, joules=None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    result = run()
    with open(args.out, "x", encoding="utf8", newline="\n") as file:
        json.dump(result, file, sort_keys=True, separators=(",", ":"), allow_nan=False)
        file.write("\n")

"""NS4 public diagnostic, specified by docs/NEC_CERTIFICATES.md."""
import argparse
from collections import Counter
from functools import lru_cache
import hashlib
from itertools import permutations
import json
import time

import numpy as np
import psutil

from .engine import interval


IDS = tuple(range(10, 42))
STATUS = ("none", "one", "many")
ORDERS = tuple(permutations(range(3)))
TRADE = (-1, 1, 1, -1, 1, -1, -1, 1)
KEYS = ("bytes", "a", "b", "c", "ab", "ac", "bc", "bag", "orbit",
        "lengths", "pairs", "union", "sum_parity", "list_parities", "inversions", "tick")


def require(ok):
    if not ok:
        raise ValueError("NS4 evidence gate failed")


def pack(item):
    return json.dumps(item, separators=(",", ":"), allow_nan=False).encode("ascii")


def decode(wire):
    op, rows = json.loads(wire)
    require(op == "pick" and len(rows) == 3)
    for row in rows:
        require(row == sorted(set(row)) and all(type(i) is int and i in IDS for i in row))
    return tuple(map(tuple, rows))


def response(status, witnesses=(), evidence=()):
    return pack(dict(status=status, w=witnesses, e=evidence))


def _distinct(pairs):
    if len(pairs) != len(dict(pairs)):
        raise ValueError("duplicate")
    return dict(pairs)


def _invalid(_):
    raise ValueError("nonfinite")


def verify(rows, payload):
    """Return parsed status, valid positive witnesses, and complete certificate."""
    invalid = (None, False, False)
    if not isinstance(rows,(list,tuple)) or len(rows)!=3:
        return invalid
    for row in rows:
        if (not isinstance(row,(tuple,list)) or len(row)>len(IDS) or
                any(type(i)!=int or i not in IDS for i in row) or sorted(set(row))!=list(row)):
            return invalid
    if type(payload) is not bytes or len(payload) > 512 or not payload.isascii():
        return invalid
    try:
        data = json.loads(payload.decode("ascii"), object_pairs_hook=_distinct,
                          parse_constant=_invalid)
    except (ValueError, RecursionError):
        return invalid
    if type(data) is not dict or set(data) != {"status", "w", "e"}:
        return invalid
    s, w, e = data["status"], data["w"], data["e"]
    if s not in STATUS:
        return invalid
    missing = (s, False, False)
    if (type(w) is not list or len(w) != STATUS.index(s)
            or any(type(x) is not int or x not in IDS for x in w)
            or sorted(set(w)) != w or any(x not in row for x in w for row in rows)):
        return missing
    if s == "many":
        return s, True, e == []
    complete = (type(e) is list and len(e) == 32
                and all(type(k) is int and (k == -1 if x in w else
                        0 <= k < 3 and x not in rows[k]) for x, k in zip(IDS, e)))
    return s, bool(w), complete


def evidence(rows, status, *, partial):
    common = set(rows[0]).intersection(rows[1])
    if not partial:
        common.intersection_update(rows[2])
    w = sorted(common)[:STATUS.index(status)]
    e = [] if status == "many" else [
        -1 if x in w else next((j for j in range(2) if x not in rows[j]), 2)
        for x in IDS]
    return w, e


def solve(rows):
    return tuple(sorted(set.intersection(*map(set, rows))))


def challenges(rows, status, w, e):
    valid = response(status, w, e)
    yield response(STATUS[(STATUS.index(status)+1) % 3], w, e)
    if status == "many":
        yield response(status, [w[0], w[0]])
    else:
        bad = e.copy()
        x = next(x for x in rows[0] if x not in w)
        bad[x-10] = 0
        yield response(status, w, bad)
    yield b'{"status":"' + status.encode("ascii") + b'",' + valid[1:]


def rearrange(code, order):
    return sum(((code >> (2-j)) & 1) << (2-i) for i, j in enumerate(order))


ACTIONS = tuple(tuple(rearrange(code, order) ^ flip for code in range(8))
                for order in ORDERS for flip in range(8))


@lru_cache(maxsize=4096)
def family(hist):
    return min(tuple(hist[i] for i in action) for action in ACTIONS)


def cells(base, t):
    return tuple(x + t*d for x, d in zip(base, TRADE))


def allocate():
    rng = np.random.default_rng(81640)
    seen, slots = set(), []
    for _ in range(2):
        group = []
        for h in range(4, 10):
            for m in (2, 2, 2, 3, 3, 3):
                for _ in range(10000):
                    extra = rng.multinomial(17-h, [1/6]*6).tolist()
                    base = (h, *(v+d for v, d in zip((1,1,4,1,4,4), extra)), 0)
                    keys = {family(cells(base, t)) for t in (0, 1, m)}
                    if seen.isdisjoint(keys):
                        seen.update(keys)
                        group.append((base, m))
                        break
                else:
                    raise ValueError("no available family")
        slots.append(group)
    return slots


def sample(hist, ids, order):
    require(sum(hist) == len(IDS) and min(hist) >= 0 and tuple(sorted(ids)) == IDS)
    assignments = [n for n, size in enumerate(hist) for _ in range(size)]
    rows = [sorted(x for x, n in zip(ids, assignments) if n & (4 >> j)) for j in order]
    return pack(["pick", rows]), tuple(sorted(ids[len(ids)-hist[-1]:]))


def fields(rows, width, tick):
    sets = tuple(map(set, rows))
    lengths = tuple(map(len, rows))
    pairs = ((0, 1), (0, 2), (1, 2))
    overlaps = tuple(len(sets[i] & sets[j]) for i, j in pairs)
    keys = [tuple(sorted((rows[i],rows[j]))) for i, j in pairs]
    union = len(set.union(*sets))
    bins = Counter(sum((4 >> j) for j, s in enumerate(sets) if x in s) for x in IDS)
    orbit = family(tuple(bins[i] for i in range(8)))
    flat = sum(rows, ())
    inv = sum(x > y for i, x in enumerate(flat) for y in flat[i+1:]) % 2
    values = (width, *rows, *keys, tuple(sorted(rows)), orbit, lengths, overlaps, union,
              sum(flat) % 2, tuple(sum(row) % 2 for row in rows), inv, tick)
    return dict(zip(KEYS, values, strict=True))


def joint(keys):
    return STATUS[min(2, keys["union"] + sum(keys["pairs"]) - sum(keys["lengths"]))]


def world(index, slots):
    rng = np.random.default_rng([81640, index])
    cases = []
    for base, m in slots:
        for order in ORDERS:
            for t in (0, 1, m):
                cases.append(sample(cells(base, t), rng.permutation(IDS).tolist(), order))
    permutation = rng.permutation(len(cases))
    visible, solutions = zip(*(cases[j] for j in permutation))
    parsed = [decode(w) for w in visible]
    features = [fields(rows, len(w), tick) for tick, (rows, w) in enumerate(zip(parsed, visible))]
    inverse = permutation.argsort()
    for k in ("bytes", "lengths", "pairs"):
        sizes = [features[j][k] for j in inverse]
        require(len(set(sizes)) > 1 and sizes[::3] == sizes[1::3] == sizes[2::3])
    for rows, answer in zip(parsed, solutions):
        require(solve(rows) == answer == tuple(x for x in IDS if all(x in r for r in rows)))
    labels = [STATUS[min(2, len(s))] for s in solutions]
    require([labels[j] for j in inverse] == list(STATUS) * 216)
    return parsed, features, labels, inverse, hashlib.sha256(b"".join(visible)).hexdigest()


def stats(outputs, labels, inverse):
    correct = np.array([s == target for (s, _, _), target in zip(outputs, labels)])
    wit = np.array([w for _, w, _ in outputs]) & correct
    certified = np.array([c for _, _, c in outputs])
    require((~certified | correct).all())
    counts = dict(status=int(correct.sum()), certified=int(certified.sum()),
                  triple_status=int(correct[inverse].reshape(-1, 3).all(axis=1).sum()),
                  triple_certified=int(certified[inverse].reshape(-1, 3).all(axis=1).sum()))
    for name in STATUS:
        subset = np.array(labels) == name
        counts["proof_" + name] = int(certified[subset].sum())
        if name != "none":
            counts["witness_" + name] = int(wit[subset].sum())
    return counts


def predict(rows, keys, rules):
    partial = {s: verify(rows, response(s, *evidence(rows, s, partial=True))) for s in STATUS}
    decisions = {}
    for k, rule in rules.items():
        counts = rule.get(keys[k], {})
        guess = max(STATUS, key=lambda s: counts.get(s, 0))
        decisions[k] = partial[guess]
    decisions["joint"] = partial[joint(keys)]
    status = STATUS[min(len(solve(rows)), 2)]
    w, e = evidence(rows, status, partial=False)
    decisions["solver"] = verify(rows, response(status, w, e))
    decisions["empty"] = verify(rows, response(status))
    for invalid in challenges(rows, status, w, e):
        require(not verify(rows, invalid)[2])
    return decisions


def run():
    start = time.perf_counter()
    pools, process = allocate(), psutil.Process()
    peak = process.memory_info().rss
    rules = {k: {} for k in KEYS}
    records, digests = [], {}
    for i in range(120,160):
        parsed, features, labels, inverse, digest = world(i, pools[int(i >= 140)])
        digests[i] = digest
        if i < 140:
            for keys, label in zip(features, labels):
                for key in KEYS:
                    rules[key].setdefault(keys[key], Counter())[label] += 1
        else:
            outputs = {k: [] for k in (*KEYS, "solver", "empty", "joint")}
            for rows, keys in zip(parsed, features):
                require(keys["bag"] not in rules["bag"] and keys["orbit"] not in rules["orbit"])
                for key, out in predict(rows, keys, rules).items():
                    outputs[key].append(out)
            scores = {key: stats(out, labels, inverse) for key, out in outputs.items()}
            require(scores["solver"]["certified"] == 648 and scores["empty"]["certified"] == 0)
            require(scores["joint"]["status"] == 648)
            records.append(dict(world=i, scores=scores))
        peak = max(peak, process.memory_info().rss)
        require(peak < 512*2**20 and time.perf_counter()-start < 180)
    summaries = {}
    for name in records[0]["scores"]:
        rows = [entry["scores"][name] for entry in records]
        rates = {k: [r[k] / (648 if k in ("status","certified") else 216) for r in rows]
                 for k in rows[0]}
        rates["excess"] = [(3*x-1)/2 for x in rates["status"]]
        summaries[name] = {k: interval(v) for k, v in rates.items()}
    flags = [k for k in KEYS if summaries[k]["status"]["mean"] >= .4]
    return dict(study="NS4", pools=pools, wire_sha256=digests, worlds=records,
                slots={k:len(v) for k,v in rules.items()}, flags=flags, summary=summaries,
                corruptions_rejected=len(records)*3*648,
                sampled_peak_bytes=peak, seconds=time.perf_counter()-start, joules=None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    results = run()
    with open(args.out, "x", encoding="utf8", newline="\n") as handle:
        json.dump(results, handle, allow_nan=False, sort_keys=True, separators=(",", ":"))
        handle.write("\n")

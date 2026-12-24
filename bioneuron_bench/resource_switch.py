"""ER2. Trusted external readout on paired stable and switching streams."""
import argparse
from hashlib import sha256
from pathlib import Path
from time import perf_counter_ns

import numpy as np

from .api import Unsupported
from .bns13 import canonical, must
from .nec_custom import source_hash
from .nec_release import safe_path
from .resource_parity import Readout

WIDTHS = (64, 256)
ARMS = (("stable", "spike"), ("stable", "clip"), ("switch", "spike"), ("switch", "clip"))
STARTER = b"""# Trusted local starter. Inspect before execution.
import sys
import numpy as np
from bioneuron_bench.resource_switch import run


class Delta:
    def declaration(self, h):
        return dict(drive_macs=h, learn_macs=h, scalar_ops=2, writes=h, extra_bytes=0)

    def drive(self, weights, features):
        return float(weights @ features)

    def update(self, weights, features, scratch, q, label):
        np.multiply(features, (label-q)*(0.5/len(weights)), out=scratch)
        weights += scratch


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Provide one new JSON path.")
    print(run(lambda h: Delta(), __file__, sys.argv[1]))
"""


def inputs(w):
    source, rules, neural, order = (np.random.default_rng([881042, w, k]) for k in range(1, 5))
    x = (2*source.integers(2, size=(1920, 8))-1).astype(float)
    i, j, k, l = rules.permutation(8)[:4]
    a = x[:, i]*x[:, j]
    b = x[:, k]*x[:, l]
    return x, a, b, neural.normal(size=(256, 8))/np.sqrt(8), order


def envelope(h):
    return dict(drive_macs=h, learn_macs=h, scalar_ops=2, writes=h, extra_bytes=0)


def arm(factory, x, a, b, matrix, schedule, kind):
    h = len(matrix)
    try:
        procedure = factory(h)
    except Unsupported:
        return None
    must(canonical(procedure.declaration(h)) == canonical(envelope(h)))
    must(schedule in ("stable", "switch") and len(x) == len(a) == len(b) == 1920)
    model = Readout(matrix, kind)
    budget = model.budget()
    fires = updates = 0
    replies, hidden = bytearray(), sha256()
    bins = np.zeros((30, 7), dtype=np.int64)
    start = perf_counter_ns()
    for t, observation in enumerate(x):
        np.matmul(model.proj, observation, out=model.u)
        np.multiply(model.state, .75, out=model.tmp)
        model.u += model.tmp
        np.greater_equal(model.u, 1., out=model.mask)
        np.copyto(model.spike, model.mask)
        np.maximum(model.u, 0., out=model.clip)
        np.minimum(model.clip, 1., out=model.clip)
        model.state[:] = model.u
        model.state[model.mask] = 0.
        hidden.update(model.spike)
        hidden.update(model.clip)
        fires += int(model.mask.sum())
        model.feature.flags.writeable = model.weights.flags.writeable = False
        q = procedure.drive(model.weights, model.feature)
        must(type(q) is float and np.isfinite(q))
        guess = 1 if q >= 0 else -1
        replies.append(int(guess == 1))
        consequence = b[t] if schedule == "switch" and 640 <= t < 1280 else a[t]
        hit = guess == consequence
        same = a[t] == b[t]
        bins[t//64] += [hit, guess == a[t], guess == b[t], q == 0, same,
                       hit and same, hit and not same]
        if t % 640 < 512:
            model.weights.flags.writeable = True
            model.tmp.fill(0.)
            must(procedure.update(model.weights, model.feature, model.tmp, q, int(consequence)) is None)
            updates += 1
        model.weights.flags.writeable = model.feature.flags.writeable = True
        must(model.weights.shape == model.feature.shape == model.tmp.shape == (h,))
        must(model.weights.dtype == model.feature.dtype == model.tmp.dtype == np.float64)
        must(np.isfinite(model.weights).all())
    elapsed = perf_counter_ns()-start
    must(updates == 1536 and len(replies) == 1920 and model.budget() == budget)
    must(np.array_equal(bins[:, 0], bins[:, 5]+bins[:, 6]))
    return dict(kind=kind, schedule=schedule, bins=bins.tolist(), spikes=fires,
                elapsed_ns=elapsed, hidden=hidden.hexdigest(), decisions=sha256(replies).hexdigest(),
                prefix=sha256(replies[:640]).hexdigest(), persistent_bytes=budget[0],
                array_bytes=budget[1], teaching_calls=updates, evaluator_macs=9*h*1920,
                comparisons=h*3*1920, declared_macs=(updates+1920)*h,
                declared_writes=updates*h, declared_scalar_ops=2*updates)


def checked(rows):
    must(len(rows) == 4)
    if all(r is None for r in rows):
        return False
    must(all(r is not None for r in rows))
    must({(r["schedule"], r["kind"]) for r in rows} == set(ARMS))
    for key in ("hidden", "spikes", "array_bytes", "persistent_bytes", "teaching_calls",
                "evaluator_macs", "comparisons", "declared_macs", "declared_writes",
                "declared_scalar_ops"):
        must(len({r[key] for r in rows}) == 1)
    for kind in ("spike", "clip"):
        left, right = [r for r in rows if r["kind"] == kind]
        must(left["prefix"] == right["prefix"] and left["bins"][:10] == right["bins"][:10])
    return True


def world(factory, w):
    x, a, b, matrix, order = inputs(w)
    panels = []
    for h in WIDTHS:
        rows = [arm(factory, x, a, b, matrix[:h], *ARMS[i]) for i in order.permutation(4)]
        tested = checked(rows)
        panels.append(dict(width=h, status="tested" if tested else "unsupported",
                           rows=rows if tested else None))
    return panels


def analyze(worlds):
    must(len(worlds) == 20)
    ids = np.random.default_rng(881043).integers(20, size=(5000, 20))

    def ci(x):
        return [float(x.mean()), *np.percentile(x[ids].mean(1), [2.5, 97.5]).tolist()]

    estimates = []
    for i, h in enumerate(WIDTHS):
        statuses = {w[i]["status"] for w in worlds}
        must(len(statuses) == 1)
        if statuses == {"unsupported"}:
            estimates.append(dict(width=h, status="unsupported", estimates=None))
            continue
        for kind in ("spike", "clip"):
            def values(name):
                rows = [next(r for r in w[i]["rows"] if r["schedule"] == name and r["kind"] == kind)
                        for w in worlds]
                return np.array([r["bins"] for r in rows], dtype=float)

            active, stable = values("switch"), values("stable")
            diff = (active[:, :, 0]-stable[:, :, 0])/64
            effects = dict(primary=ci(diff[:, 17]-diff[:, 10]), initial=ci(diff[:, 10]),
                           late=ci(diff[:, 17]), return_gap=ci(diff[:, 20]))
            for name, raw in (("switch", active), ("stable", stable)):
                effects[name] = dict(curve=(raw[:, :, 0].mean(0)/64).tolist(),
                                     held=[ci(raw[:, k:k+2, 0].mean(1)/64) for k in (8, 18, 28)],
                                     counts=raw.sum(0).astype(int).tolist())
            estimates.append(dict(width=h, kind=kind, status="tested", estimates=effects))
    return estimates


def run(factory, source, output):
    path = Path(output)
    target = safe_path(path.parent)/path.name
    must(target.suffix == ".json" and not target.exists() and not target.is_symlink())
    pin = source_hash(source)
    worlds = [world(factory, w) for w in range(20)]
    must(source_hash(source) == pin)
    evidence = dict(version="ER2", source_sha256=pin, official=False, score=None, eligible=False,
                    energy_j=None, participant_cost="declared", worlds=worlds,
                    estimates=analyze(worlds))
    data = canonical(evidence)+b"\n"
    with target.open("xb") as handle:
        handle.write(data)
    return sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["init"])
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    target = safe_path(args.file.parent)/args.file.name
    must(target.suffix == ".py" and target.name not in ("__main__.py", "__init__.py"))
    must(not target.is_symlink())
    with target.open("xb") as handle:
        handle.write(STARTER)
    print(source_hash(target))


if __name__ == "__main__":
    main()

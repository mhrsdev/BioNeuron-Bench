"""Development-only sensitivity to the public distribution shift."""
import argparse
import csv
from dataclasses import replace
import hashlib
import json
from pathlib import Path

import numpy as np

from .baselines import REGISTRY
from .engine import exercise, interval, seed_pair
from .tasks import generate


MODELS = ("statistical", "local_snn", "mlp", "random")
AXIS = "generalization"


def conditions():
    yield from ((name, 0.) for name in ("original", "remove", "only", "restore"))
    for v in (.05, .10, .25):
        for name in ("support", "negative", "positive", "feedback"):
            yield name, v


def transform(stream, level, index, name, value):
    draws = np.random.default_rng([91310, level, index]).random((2, 48))
    out = []
    changed = 0
    for i, t in enumerate(stream):
        x = t.x.copy()
        query = i >= 48
        assert query == t.score and t.feedback != query
        reveal = query and name == "feedback" and draws[1, i-48] < value
        # x0 sign is noise-safe and already carries any active sign transform.
        gain = {5: 1-.35*x[15], 6: .5 if query else 1.,
                7: .5 if x[13] else 1.}.get(level, 1.)
        side = np.sign(x[0])
        if name == "remove":
            x[4:8] = 0
        elif name == "only":
            x[:4] = x[8:] = 0
        elif name == "support" and not query and draws[0, i] < value:
            x[4:8] -= 1.5*gain*side
            changed += 1
        elif query and name in ("restore", "positive", "negative"):
            a = {"restore": .75, "positive": value, "negative": -value}[name]
            x[4:8] += (a+.75)*gain*side
        assert np.abs(x).max() <= 1
        out.append(replace(t, x=x, feedback=bool(t.feedback or reveal)))
    return out, changed


def decoder(stream, level, j):
    def bit(t):
        return int(t.x[j] > 0) ^ int(level == 7 and t.x[12] == 1.)
    polarity = bit(stream[0]) ^ stream[0].target
    pred = [bit(t) ^ polarity for t in stream]
    assert all(y == t.target for y, t in zip(pred[:48], stream))
    pred[0] = 0  # no feedback before the first prediction
    return pred


def run(reference):
    with reference.open(encoding="utf8") as f:
        old = {(r["model"], int(r["level"]), int(r["index"])): r
               for r in csv.DictReader(f) if r["axis"] == AXIS}
    rows = []
    for level in range(1, 8):
        for index in range(5):
            data, seed = seed_pair(AXIS, level, index)
            stream = generate(AXIS, level, data)
            twin = [replace(t, target=t.target ^ int(t.score)) for t in stream]
            for t, b in zip(stream, twin):
                assert t.x.tobytes() == b.x.tobytes()
                assert (not t.feedback or t.target == b.target)
            assert len(stream) == 96 and sum(t.target for t in stream[48:]) == 24
            for name, value in conditions():
                batch, flips = transform(stream, level, index, name, value)
                for model in MODELS + (("sign0", "sign4") if name == "original" else ()):
                    if model in MODELS:
                        result = exercise(REGISTRY[model], batch, seed, 16)
                        pred = [r[2] for r in result["rows"]]
                    else:
                        pred = decoder(batch, level, int(model[-1]))
                    receipt = hashlib.sha256(bytes(pred)).hexdigest()
                    correct = sum(y == t.target for y, t in zip(pred[48:], batch[48:]))
                    other = None
                    if name == "original":
                        alternate = (decoder(twin, level, int(model[-1])) if model not in MODELS
                                     else [r[2] for r in exercise(REGISTRY[model], twin, seed, 16)["rows"]])
                        assert pred == alternate
                        other = sum(y == t.target for y, t in zip(alternate[48:], twin[48:]))
                        assert correct + other == 48
                        if model in MODELS:
                            prev = old[model, level, index]
                            assert prev["predictions_sha256"] == receipt
                            assert float(prev["accuracy"]) == correct / 48
                        else:
                            assert correct == (48 if model == "sign0" else 0)
                    rows.append(dict(model=model, level=level, index=index, arm=name,
                                     parameter=value, support_flips=flips,
                                     reveals=sum(t.feedback for t in batch[48:]),
                                     correct=correct, twin_correct=other, prediction_sha256=receipt))
    summary = []
    for model in MODELS + ("sign0", "sign4"):
        for name, value in conditions():
            selected = [r for r in rows if (r["model"], r["arm"], r["parameter"]) ==
                        (model, name, value)]
            if not selected:
                assert model not in MODELS and name != "original"
                continue
            assert len(selected) == 35
            acc = np.array([r["correct"] for r in selected]).reshape(7, 5) / 48
            if name == "original":
                base = acc
            summary.append(dict(model=model, arm=name, parameter=value,
                                level=acc.mean(1).tolist(), accuracy=interval(acc.mean(0)),
                                change=interval((acc-base).mean(0))))
    return dict(summary=summary, rows=rows)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions must be enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, default=Path("docs/paired.csv"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = run(args.reference)
    with args.out.open("x", encoding="utf8", newline="\n") as f:
        json.dump(report, f, separators=(",", ":"), allow_nan=False)
        f.write("\n")

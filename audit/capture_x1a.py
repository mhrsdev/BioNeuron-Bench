"""XC2 trusted capture only. Run only with reviewed local Python code."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
from struct import pack

import numpy as np

from bioneuron_bench.bns13 import canonical, must
from bioneuron_bench.extreme import run, Structured, Blind
from bioneuron_bench.extreme_world import TRACKS


class _Observer:
    def __init__(self, model, sink, state):
        self.model = model
        self.sink = sink
        self.order, self.binary, self.counts = state
        for name in ("resources", "synchronize"):
            if hasattr(model, name):
                setattr(self, name, getattr(model, name))

    def reset(self, seed, width, classes):
        self.model.reset(seed, width, classes)
        self.tick = 0
        self.counts["resets"] += 1
        self.order.update(pack("<cIBB", b"R", seed, width, classes))

    def predict(self, x):
        raw = x.astype("<i2", copy=False).tobytes()
        p = self.model.predict(x)
        must(type(p) is not bool and isinstance(p, (int, np.integer)) and 0 <= p < 4,
             "one four-way class required")
        byte = bytes([int(p)])
        self.order.update(pack("<cI", b"P", self.tick) + raw + byte)
        self.binary.update(byte)
        self.sink.write(byte)
        self.tick += 1
        self.counts["predictions"] += 1
        return p

    def learn(self, tick, x, label):
        raw = x.astype("<i2", copy=False).tobytes()
        self.model.learn(tick, x, label)
        self.order.update(pack("<cII", b"L", self.tick-1, tick) + raw + bytes([label]))
        self.counts["updates"] += 1


def capture(*, models, out, tracks=TRACKS, feedback="partial"):
    """Supply reviewed X1a factories directly. Return a digest to retain separately."""
    tracks = list(tracks)
    must(type(models) is dict and 1 <= len(models) <= 9 and
         all(re.fullmatch("[A-Za-z][A-Za-z0-9_-]{0,60}", key) and callable(factory)
             and factory is not Structured and factory is not Blind for key, factory in models.items()),
         "custom factories required")
    must(feedback in ("none", "partial", "full") and tracks and set(tracks) <= set(TRACKS)
         and len(set(tracks)) == len(tracks), "scope")
    scope = dict(models=list(models), tracks=tracks, feedback=feedback)
    root = Path(out)
    root.mkdir(exist_ok=False)
    counts = dict(predictions=0, updates=0, resets=0)
    order = sha256(b"XC2/1\n" + canonical(scope) + b"\n")
    binary = sha256()
    with (root / "predictions.bin").open("xb") as handle:
        def wrap(factory):
            return lambda: _Observer(factory(), handle, (order, binary, counts))

        run(models={k: wrap(v) for k, v in models.items()}, tracks=tracks,
            feedback=feedback, out=root / "report")
    record = dict(format="XC2/1", scope=scope, counts=counts, eligible=False,
                  report_sha256=sha256((root / "report/report.json").read_bytes()).hexdigest(),
                  predictions_sha256=binary.hexdigest(), chronology_sha256=order.hexdigest())
    blob = canonical(record) + b"\n"
    with (root / "capture.json").open("xb") as file:
        file.write(blob)
    return sha256(blob).hexdigest()


class Frequency:
    def reset(self, seed, input_dim, n_classes):
        self.counts = [0] * n_classes

    def predict(self, x):
        return self.counts.index(max(self.counts))

    def learn(self, tick, x, label):
        self.counts[label] += 1

    def resources(self):
        return {"label_counters": len(self.counts)}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--frequency-demo", type=Path, required=True)
    args = cli.parse_args()
    print(capture(models={"frequency": Frequency}, out=args.frequency_demo))

"""MIT1 development counterfactual. Synthetic data, no official score."""
import argparse
from dataclasses import replace
import hashlib
import json
from pathlib import Path

import numpy as np

from .baselines import Base, Centroid, Random
from .engine import exercise, interval, seed_pair
from .tasks import generate


class SignAgreement(Base):
    """No access to environment boundaries, channel roles or query labels."""

    def __init__(self, level):
        self.undo = level == 7

    def reset(self, seed, input_dim, n_classes):
        super().reset(seed, input_dim, n_classes)
        self.valid = np.ones(18, bool)

    def hypotheses(self, x):
        sides = (x[:9] > 0) ^ bool(self.undo and x[12])
        return np.concatenate((sides, ~sides))

    def predict(self, x):
        votes = self.hypotheses(x)[self.valid]
        return int(2*votes.sum() > votes.size)

    def learn(self, x, y):
        self.valid &= self.hypotheses(x) == y


def polarity(seed):
    # Data-side alignment only. Learners do not receive this value.
    return int(np.random.default_rng(seed).integers(2))


def paired(level, index):
    data, model = seed_pair("generalization", level, index)
    extra = int(np.random.SeedSequence([8233, level, index]).generate_state(1)[0])
    assert data != extra
    flip = polarity(data) ^ polarity(extra)
    original = generate("generalization", level, data)
    second = generate("generalization", level, extra)[:48]
    perm = np.random.default_rng([8234, level, index]).permutation(9)
    assert len(original) == 96 and len(second) == 48

    def mix(t):
        x = t.x.copy()
        x[:9] = t.x[perm]
        return replace(t, x=x)

    for inverted in (0, 1):
        for varied in (False, True):
            support = []
            for t in second:
                x = t.x.copy()
                if varied:
                    gain = {5: 1-.35*x[15], 7: .5 if x[13] else 1.}.get(level, 1.)
                    side = np.sign(x[0])
                    if inverted:
                        x[:3] -= 1.30*gain*side
                    else:
                        x[4:8] -= 1.50*gain*side
                assert np.abs(x).max() <= 1
                support.append(replace(t, x=x, target=t.target ^ flip))
            test = [replace(t, target=t.target ^ inverted) for t in original[48:]]
            stream = list(map(mix, original[:48] + support + test))
            yield model, inverted, varied, stream


def run():
    rows = []
    for level in range(1, 8):
        for index in range(5):
            control = {}
            reference = None
            for seed, inverted, varied, stream in paired(level, index):
                if reference is None:
                    reference = stream
                for i, (a, b) in enumerate(zip(stream, reference)):
                    if not varied or not 48 <= i < 96:
                        assert a.x.tobytes() == b.x.tobytes()
                    assert a.feedback == (i < 96) and a.score == (i >= 96)
                    assert a.target == b.target ^ (inverted if i >= 96 else 0)
                for name, model in (("sign", SignAgreement(level)),
                                    ("centroid", Centroid()), ("random", Random())):
                    result = exercise(lambda: model, stream, seed, 16)
                    pred = bytes(row[2] for row in result["rows"])
                    if not varied:
                        assert control.setdefault(name, pred) == pred
                    rows.append(dict(model=name, level=level, index=index, inverted=inverted,
                                     varied=varied, labeled_stream_sha256=result["stream_hash"],
                                     prediction_sha256=hashlib.sha256(pred).hexdigest(),
                                     fits=int(model.valid.sum()) if name=="sign" else None,
                                     hits=sum(t.target == p for t, p in zip(stream[96:], pred[96:]))))
    summary = {}
    for name in ("sign", "centroid", "random"):
        matrix = np.array([r["hits"] for r in rows if r["model"] == name])
        paired_hits = matrix.reshape(7, 5, 2, 2)
        assert (paired_hits[:, :, :, 0].sum(2) == 48).all()
        scores = paired_hits.mean(0) / 48
        for label, values in (("original", scores[:, 0]), ("inverted", scores[:, 1]),
                              ("equal", scores.mean(1))):
            a, b = values.T
            summary[name+"_"+label] = dict(repeated=interval(a), varied=interval(b),
                                           change=interval(b-a))
    return dict(summary=summary, rows=rows)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = run()
    with args.out.open("x", encoding="utf8", newline="\n") as f:
        json.dump(report, f, separators=(",", ":"), allow_nan=False)
        f.write("\n")

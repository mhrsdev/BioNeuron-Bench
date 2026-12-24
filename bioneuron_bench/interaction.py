"""AV3. Crossed agreement under partial observation, offline development only."""
import argparse
from hashlib import sha256
from pathlib import Path
from time import perf_counter

import numpy as np

from . import agreement as av
from .bns13 import canonical, loads, must
from .nec_release import regular, safe_path

PIN = "8d65a1b247a273e9a6b0d65b8ebadc779568c2ee71e060de562b6ffc5e508b58"


def quarter(x, seed):
    must(x.ndim in (2, 3) and x.shape[1:] in ((16000,), (32, 32)))
    out = np.zeros_like(x)
    for i, j in enumerate(np.random.default_rng(seed).integers(4, size=len(x))):
        if x.ndim == 2:
            index = (i, slice(j*4000, (j+1)*4000))
        else:
            r, c = divmod(j, 2)
            index = (i, slice(r*16, (r+1)*16), slice(c*16, (c+1)*16))
        out[index] = x[index]
    return out


def features(x):
    if x.ndim == 2:
        return np.stack([av.vector(row, "spectrum") for row in x])
    return x.reshape(len(x), -1)


def normalize(x, center):
    x = x - center
    must(np.isfinite(x).all())
    return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)


def channel(x, labels):
    must(set(labels) == {0, 1} and labels.shape == (len(x),))
    values = features(x)
    center = values.mean(0)
    train = normalize(values, center)
    signed = 2*labels-1
    gram = train @ train.T
    coeff = np.linalg.solve(gram + np.eye(len(x)), signed)

    def project(raw):
        k = normalize(features(raw), center) @ train.T
        return k, k @ coeff >= 0

    return gram, signed, project


def solve(g, h, target):
    must(np.all(target.sum(0) == 0) and np.all(target.sum(1) == 0))
    a, u = np.linalg.eigh(g)
    b, v = np.linalg.eigh(h)
    c = u @ ((u.T @ target @ v)/(1 + np.outer(a, b))) @ v.T
    residual = float(np.max(np.abs(g @ c @ h + c - target)))
    must(residual < 1e-7)
    return c, residual


def fit(audio, words, images, digits):
    g, y, encode_a = channel(audio, words)
    h, z, encode_v = channel(images, digits)
    target = 2*(words[:, None] == digits[None, :]).astype(int)-1
    c, residual = solve(g, h, target)

    def predict(a, v):
        k, p = a
        l, q = v
        raw = k @ target @ l.T
        must(np.max(np.abs(raw - np.outer(k @ y, l @ z))) < 1e-7)
        return dict(early=k @ c @ l.T >= 0, late=p[:, None] == q[None, :],
                    similarity=raw >= 0, additive=np.ones(raw.shape, dtype=bool))

    return encode_a, encode_v, predict, residual


def rectangles(p):
    return int(np.count_nonzero((p == p[0, 0]) != (p[:, :1] == p[:1, :])))


def counts(y, z, a, v, zero_a, zero_v, predict, seed):
    truth = y[:, None] == z[None, :]
    preds = predict(a, v)
    late = av.crossed(a[1], y, v[1], z)
    must(rectangles(preds["late"]) == 0)
    ac, vc = int((a[1] == y).sum()), int((v[1] == z).sum())
    must(late["correct"] == int((preds["late"] == truth).sum()))
    ablated = {}
    for key, changed in (("zero_audio", predict(zero_a, v)), ("zero_image", predict(a, zero_v))):
        ablated[key] = {k: int((changed[k] == truth).sum()) for k in ("early", "late")}
        must(all(n*2 == truth.size for n in ablated[key].values()))
    perm = np.random.default_rng(743000 + seed).permutation(len(y))
    metrics = {k: (pred == truth) for k, pred in preds.items()}
    for key in ("early", "late"):
        metrics[key + "_shuffle"] = preds[key][perm] == truth
    row = dict(draw=seed, correct={k: int(x.sum()) for k, x in metrics.items()},
               confusion={k: av.cm(truth, pred) for k, pred in preds.items()},
               audio_hits=ac, image_hits=vc, audio_cm=av.cm(y, a[1]), image_cm=av.cm(z, v[1]),
               both_correct=ac*vc, both_wrong=(len(y)-ac)*(len(z)-vc),
               early_late_different=int((preds["early"] != preds["late"]).sum()),
               rectangle_errors=rectangles(preds["early"]), ablated_correct=ablated)
    return row, metrics


def weights(y, rng):
    ids = av.resample(y, rng)
    return np.stack([(ids == i).mean(1) for i in range(len(y))], axis=1)


def summarize(rows, totals, clean, u, v):
    avg = {k: m/len(rows) for k, m in totals.items()}
    contrasts = {"early_minus_late": avg["early"] - avg["late"]}
    for key in ("early", "late"):
        contrasts[key + "_minus_clean"] = avg[key] - clean[key]
    stats = {}
    for k, m in {**avg, **contrasts}.items():
        boot = ((u @ m)*v).sum(1)
        stats[k] = dict(mean=float(m.mean()), ci95=av.ci(boot))
    return dict(draws=len(rows), pairs=len(rows)*u.shape[1]*v.shape[1],
                joint_error_draws=sum(r["audio_hits"] < u.shape[1] and
                                      r["image_hits"] < v.shape[1] for r in rows),
                totals={k: int(m.sum()) for k, m in totals.items()}, stats=stats, rows=rows)


def evaluate(source):
    (audio, words, x, y), (images, digits, w, z) = av.materialize(source, 1000, "raw")
    must(len(y) == len(z) == 24 and len(audio) == len(images) == 192)
    ea, ev, predict, residual = fit(audio, words, images, digits)
    rng = np.random.default_rng(744000)
    u, v = weights(y, rng), weights(z, rng)
    zero_a, zero_v = ea(np.zeros_like(x)), ev(np.zeros_like(w))
    intact_a, intact_v = ea(x), ev(w)
    groups = {key: ([], {}) for key in ("clean", "mask_audio", "mask_image", "mask_both")}
    for s in range(20):
        masked_x, masked_w = quarter(x, 741000+s), quarter(w, 742000+s)
        masked_a, masked_v = ea(masked_x), ev(masked_w)
        for name, (rows, totals) in groups.items():
            if s and name == "clean":
                continue
            aa = name in ("mask_audio", "mask_both")
            vv = name in ("mask_image", "mask_both")
            row, metrics = counts(y, z, masked_a if aa else intact_a,
                                  masked_v if vv else intact_v, zero_a, zero_v, predict, s)
            row["silent"] = int((~(masked_x if aa else x).any(1)).sum())
            row["blank"] = int((~(masked_w if vv else w).any((1, 2))).sum())
            rows.append(row)
            for k, m in metrics.items():
                totals[k] = totals.get(k, 0) + m.astype(int)
    clean = groups["clean"][1]
    return dict(max_residual=residual, conditions={
        key: summarize(rows, totals, clean, u, v) for key, (rows, totals) in groups.items()})


def run(speech, digits, approved, destination):
    start = perf_counter()
    target = safe_path(destination.parent)/destination.name
    must(target.suffix == ".json" and not target.is_symlink() and not target.exists())
    approved_record = canonical(loads(regular(safe_path(approved), 65536)))
    must(sha256(approved_record + b"\n").hexdigest() == PIN)
    source, receipt = av.inputs(speech, digits)
    must(canonical(receipt) == approved_record)
    result = evaluate(source)
    result.update(version="AV3", eligible=False, official=False, score=None, energy_j=None,
                  speakers=24, images=24, approved_sha256=PIN, elapsed_s=perf_counter()-start)
    data = canonical(result) + b"\n"
    with target.open("xb") as f:
        f.write(data)
    return sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("speech", "digits", "approved", "destination"):
        parser.add_argument(key, type=Path)
    print(run(**vars(parser.parse_args())))


if __name__ == "__main__":
    main()

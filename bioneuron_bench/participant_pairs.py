"""CX6. Offline paired local development, with explicit trusted Python invocation."""
import argparse
import csv
from hashlib import sha256
from html import escape
from io import StringIO
from pathlib import Path
import re
from time import perf_counter_ns
from zipfile import BadZipFile

import numpy as np

from . import agreement as av
from . import release_scope
from .api import Unsupported
from .bns13 import canonical, digest, loads, must
from .interaction import PIN
from .nec_release import regular, safe_path
from .participant import NAMES, source_hash

STARTER = b"""# Inspect this local code before running it. Only use trusted implementations.
from bioneuron_bench.api import Unsupported
from bioneuron_bench.participant_pairs import Nearest, submit


def factory():
    return Nearest()


if __name__ == "__main__":
    submit(factory, __file__)
"""
CHANNELS = ("audio", "image")
FIELDS = ("ms", "mask", "status", "eligible", "pairs", "calls", "correct", "tn", "fp",
          "fn", "tp", "signed", "input_array_bytes", "fit_ns", "loop_ns", "p50_ns",
          "p95_ns", "p99_ns", "model_bytes", "energy_j")
TIMES = ("fit_ns", "loop_ns", "p50_ns", "p95_ns", "p99_ns")
NOTICE = ("CX6 local development only. Eligible = false. Energy and model memory unavailable. "
          "Counts are paired across shared inputs. Timing and predictions are unauthenticated.")


def hex_id(x):
    must(type(x) is str and re.fullmatch("[0-9a-f]{64}", x))
    return x


def local(path):
    root = safe_path(path)
    data = loads(regular(safe_path(root/"manifest.json"), 512*1024))
    must(type(data) is dict and set(data) == {"version", "provenance", "permitted", "items"})
    must(data["version"] == "CX6-local" and data["permitted"] is True)
    prov = data["provenance"]
    must(type(prov) is dict and set(prov) == set(CHANNELS))
    for entry in prov.values():
        must(type(entry) is dict and set(entry) == {"source", "license"})
        must(all(type(s) is str and 1 <= len(s.strip()) <= 512 and s.isprintable()
                 for s in entry.values()))
    must(type(data["items"]) is list and 8 <= len(data["items"]) <= 432)
    groups = {}
    seen = set()
    rows = [[[], []], [[], []]]
    for item in data["items"]:
        must(type(item) is dict and set(item) == {"channel", "split", "label", "group", "sha256"})
        channel = CHANNELS.index(item["channel"])
        split = ("train", "dev").index(item["split"])
        label = item["label"]
        must(type(label) is int and label in (0, 1))
        group = (channel, hex_id(item["group"]))
        must(groups.setdefault(group, split) == split)
        pin = hex_id(item["sha256"])
        raw = regular(safe_path(root/(pin+".bin")), 32000)
        must(sha256(raw).hexdigest() == pin)
        if channel == 0:
            must(len(raw) % 2 == 0)
            key = (channel, sha256(raw.ljust(32000, b"\x00")).digest())
            array = np.frombuffer(raw, dtype="<i2")
        else:
            must(len(raw) == 1024 and max(raw) <= 1)
            key = (channel, pin)
            array = np.frombuffer(raw, dtype=np.uint8).reshape(32, 32)
        must(key not in seen)
        seen.add(key)
        rows[channel][split].append((array, label))
    for channel in rows:
        for items, limit in zip(channel, [96, 12], strict=True):
            count = sum(y for _, y in items)
            must(0 < count <= limit and len(items) == count*2)
    return rows, digest(data)


def ingest(args):
    if args.local:
        items, pin = local(args.local)
        kind = "declared-local"
    else:
        speech, images, receipt = args.av2
        approved = canonical(loads(regular(safe_path(receipt), 65536)))
        pin = sha256(approved+b"\n").hexdigest()
        must(pin == PIN)
        items, current = av.inputs(speech, images)
        must(canonical(current) == approved)
        kind = "approved-AV2"
    counts = [[len(part) for part in channel] for channel in items]
    return items, dict(route=kind, sha256=pin, audio=counts[0], image=counts[1])


class Nearest:
    """Nearest means for each component, equality decoder and class 0 ties."""

    def fit(self, audio, words, images, digits):
        self.means = [[data[labels == y].mean(0) for y in (0, 1)]
                      for data, labels in ((audio, words), (images, digits))]

    def predict(self, prefix, image):
        a, b = [np.square(x-m1).sum() < np.square(x-m0).sum()
                for x, (m0, m1) in zip((prefix, image), self.means, strict=True)]
        return int(a == b)


def assess(model, signals, pictures, truth, mask):
    durations = []

    def timed(x, v):
        start = perf_counter_ns()
        out = model.predict(x, v)
        durations.append(perf_counter_ns()-start)
        return out

    begin = perf_counter_ns()
    answer = av.cross_predict(timed, signals, pictures, mask)
    end = perf_counter_ns()
    if mask in ("zero_audio", "both_zero"):
        must(np.all(answer == answer[:1]))
    if mask in ("zero_image", "both_zero"):
        must(np.all(answer == answer[:, :1]))
    stats = [int(x) for x in np.percentile(durations, [50, 95, 99])]
    return dict(calls=len(durations), loop_ns=end-begin, p50_ns=stats[0],
                p95_ns=stats[1], p99_ns=stats[2], matrix=av.cm(truth, answer))


def trial(factory, prepared, truth):
    (train_a, words, x, _), (train_v, digits, v, _) = prepared
    start = perf_counter_ns()
    try:
        model = factory()
    except Unsupported:
        return None
    model.fit(train_a.copy(), words.copy(), train_v.copy(), digits.copy())
    fit_ns = perf_counter_ns()-start
    masks = {key: assess(model, x, v, truth, key) for key in av.MASKS}
    return dict(fit_ns=fit_ns, masks=masks)


def valid_n(x):
    must(type(x) is int and 0 <= x < 2**53)
    return x


def validate(row, truth):
    must(type(row) is dict and set(row) == {"calls", "loop_ns", "p50_ns",
                                           "p95_ns", "p99_ns", "matrix"})
    must(valid_n(row["calls"]) == truth.size)
    must(valid_n(row["p50_ns"]) <= valid_n(row["p95_ns"]) <=
         valid_n(row["p99_ns"]) <= valid_n(row["loop_ns"]))
    matrix = row["matrix"]
    must(type(matrix) is list and len(matrix) == 2)
    for pair in matrix:
        must(type(pair) is list and len(pair) == 2)
        must(sum(valid_n(x) for x in pair)*2 == truth.size)
    return [n for pair in matrix for n in pair]


def evaluate(args, factory, source_sha, replay=None):
    items, receipt = ingest(args)
    rows, ledger = [], []
    if replay is not None:
        must(type(replay) is list and len(replay) == len(av.sx.PREFIX_MS))
    for i, ms in enumerate(av.sx.PREFIX_MS):
        prepared = av.materialize(items, ms, "raw")
        y, z = (part[-1] for part in prepared)
        truth = y[:, None] == z[None, :]
        record = trial(factory, prepared, truth) if replay is None else replay[i]
        ledger.append(record)
        size = sum(arr.nbytes for part in prepared for arr in part)
        if record is not None:
            must(type(record) is dict and set(record) == {"fit_ns", "masks"})
            valid_n(record["fit_ns"])
            must(type(record["masks"]) is dict and set(record["masks"]) == set(av.MASKS))
        for mask in av.MASKS:
            row = dict.fromkeys(FIELDS)
            row.update(ms=ms, mask=mask, eligible=False, pairs=truth.size,
                       input_array_bytes=size, status="unsupported", calls=0)
            if record is not None:
                obs = record["masks"][mask]
                tn, fp, fn, tp = validate(obs, truth)
                hits = tn + tp
                if mask != "joint":
                    must(2*hits == truth.size)
                    remaining = dict(zero_image=len(z), zero_audio=len(y), both_zero=truth.size)
                    must(fp == tp and (2*tp) % remaining[mask] == 0)
                row.update(status="tested", calls=obs["calls"], correct=hits, tn=tn, fp=fp,
                           fn=fn, tp=tp, signed=2*hits/truth.size-1, fit_ns=record["fit_ns"])
                row.update({k: obs[k] for k in TIMES[1:]})
            rows.append(row)
    return dict(protocol="CX6", eligible=False, official=False, score=None, notice=NOTICE,
                source_sha256=source_sha, inputs=receipt, scope_lock=digest(release_scope.locked()),
                rows=rows, ledger=ledger)


def render(data):
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(data["rows"])
    info = data["inputs"]
    label = "CX6 | Paired agreement"
    notes = [NOTICE, "Input route "+info["route"]+". Train and development counts, audio "
             +str(info["audio"])+", images "+str(info["image"])+".",
             "Signed = 2 × correct / pairs − 1. Fit includes construction and training copies, "
             "repeated across masks for the same prefix. Loop includes evaluation copies. "
             "Callback percentiles exclude input copies. Input bytes count prepared arrays once. "
             "N/A denotes unavailable values.",
             "Input SHA-256 "+info["sha256"], "Source SHA-256 "+data["source_sha256"],
             "Scope digest "+data["scope_lock"]]
    keys = ("ms", "mask", "status", "correct", "pairs", "signed", "fit_ns", "loop_ns",
            "p50_ns", "p95_ns", "p99_ns", "input_array_bytes")
    md = ["# "+label, "", "\n\n".join(notes), "", " | ".join(keys), " | ".join(["---"]*len(keys))]
    web = ['<!doctype html><html lang="en"><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           '<title>'+label+'</title><style>body{font:1rem/1.55 system-ui;margin:auto;'
           'max-width:78rem;padding:1rem;overflow-wrap:anywhere}section{overflow:auto}'
           'table{border-collapse:collapse}th,td{white-space:nowrap;padding:.45rem;'
           'border-bottom:1px solid #687586}thead{background:#e1eff9}</style>',
           '<main><h1>'+label+'</h1>', *['<p>'+escape(note)+'</p>' for note in notes],
           '<a href="cells.csv">CSV</a> · <a href="results.json">JSON</a>',
           '<section tabindex="0" aria-label="Mask results"><table><caption>Prefix in ms, '
           'durations in ns</caption><thead><tr>',
           ''.join('<th scope="col">'+key+'</th>' for key in keys)+'</tr></thead><tbody>']
    for row in data["rows"]:
        values = ["N/A" if row[k] is None else str(row[k]) for k in keys]
        md.append(" | ".join(values))
        web.append('<tr><th scope="row">'+values[0]+'</th>'+
                   ''.join('<td>'+escape(x)+'</td>' for x in values[1:])+'</tr>')
    web.append("</tbody></table></section>")
    return dict(zip(NAMES, (canonical(data)+b"\n", out.getvalue().encode(),
                            ("\n".join(md)+"\n").encode(), ("\n".join(web)+"\n").encode()),
                    strict=True))


def identity(source):
    return sha256(STARTER).hexdigest() if source is None else source_hash(source)


def run(args, factory, source):
    must(source is not None or factory is Nearest)
    root = safe_path(args.path.parent)/args.path.name
    must(not root.is_symlink() and not root.exists())
    pin = identity(source)
    data = evaluate(args, factory, pin)
    must(pin == identity(source))
    result = render(data)
    root.mkdir()
    for name, raw in result.items():
        with (root/name).open("xb") as f:
            f.write(raw)
    return digest(data)


def verify(args):
    root = safe_path(args.path)
    must({p.name for p in root.iterdir()} == set(NAMES))
    raw = {key: regular(safe_path(root/key), 512*1024) for key in NAMES}
    saved = loads(raw["results.json"])
    must(type(saved) is dict and type(saved["ledger"]) is list)
    if args.source is None:
        must(all(x is not None for x in saved["ledger"]))
    checked = evaluate(args, None, identity(args.source), replay=saved["ledger"])
    must(render(checked) == raw)
    return digest(checked)


def arguments(parser):
    parser.add_argument("path", type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--local", type=Path)
    group.add_argument("--av2", type=Path, nargs=3, metavar=("ZIP", "DIGITS", "RECEIPT"))


def submit(factory, source):
    parser = argparse.ArgumentParser(description=__doc__)
    arguments(parser)
    print("CX6 unranked", run(parser.parse_args(), factory, source))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("init").add_argument("path", type=Path)
    arguments(sub.add_parser("demo"))
    checker = sub.add_parser("verify")
    arguments(checker)
    checker.add_argument("--source", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == "init":
            must(args.path.suffix == ".py" and args.path.name not in ("__main__.py", "__init__.py"))
            path = safe_path(args.path.parent)/args.path.name
            must(not path.is_symlink())
            with path.open("xb") as f:
                f.write(STARTER)
            value = identity(path)
        elif args.action == "demo":
            value = run(args, Nearest, None)
        else:
            value = verify(args)
        print("CX6 unranked", args.action, value)
        return 0
    except (KeyError, ValueError, TypeError, IndexError, OSError, AttributeError,
            RecursionError, BadZipFile):
        print("CX6 rejected. Check the manifest, data, model and all output files.")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

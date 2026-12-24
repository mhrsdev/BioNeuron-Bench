"""XC1. Public X1a report consistency only. Never load a submitted adapter."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sys
import tempfile

import numpy as np

from bioneuron_bench.bns13 import canonical, loads, must
from bioneuron_bench.extreme_reports import export
from bioneuron_bench.extreme_world import MODEL_SEEDS, TRACKS
from bioneuron_bench.nec_release import regular, safe_path
from bioneuron_bench.signed_metrics import whole_world

if __package__:
    from .extreme_replay import reference
else:
    # Only the adjacent reviewed audit helper, never the report folder.
    if not sys.flags.isolated:
        raise SystemExit("Run python -I -B audit/custom_x1a.py ...")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from extreme_replay import reference

MIB = 1024 * 1024
LIMITS = {"report.json": 16*MIB, "events.jsonl": 64*MIB, "summary.csv": 2*MIB,
          "index.html": MIB, "REPORT.md": MIB}
TIMING = {"prediction", "learning", "wall_s", "cpu_s", "events_s", "rss_end"}
META = {"machine", "os", "python", "numpy"}


def same(actual, expected, label):
    must(canonical(actual) == canonical(expected), label)


def packet(folder):
    folder = safe_path(folder)
    must(folder.is_dir() and {p.name for p in folder.iterdir()} == LIMITS.keys(), "files")
    files = {name: regular(safe_path(folder / name), n) for name, n in LIMITS.items()}
    data = loads(files.pop("report.json").decode("utf8"))
    must(type(data) is dict, "report")
    same(data["files"], {k: sha256(v).hexdigest() for k, v in files.items()}, "file hashes")
    return data, files


def header(d, models, tracks, feedback):
    must(type(models) is list and 1 <= len(models) <= 9 and len(set(models)) == len(models)
         and all(re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,60}", m) for m in models), "models")
    must(type(tracks) is list and tracks and len(set(tracks)) == len(tracks)
         and set(tracks) <= set(TRACKS) and feedback in ("none", "partial", "full"), "schedule")
    expected = dict(models=models, tracks=tracks, feedback=feedback, worlds=5, levels=12,
                    model_seeds=MODEL_SEEDS, suite="X1a", official=False, bns=None)
    must(set(d) == expected.keys() | META | {"files", "rows", "summary"}, "header fields")
    same({k: d[k] for k in expected}, expected, "expected panel")
    must(all(type(d[k]) is str for k in META), "environment")
    must(type(d["rows"]) is list and len(d["rows"]) == len(models)*len(tracks)*60, "coverage")


def telemetry(row, events, updates):
    def numeric(x):
        return type(x) in (int, float) and 0 <= x < 1e30
    for k in ("cpu_s", "events_s", "wall_s"):
        must(numeric(row[k]) and (k == "cpu_s" or row[k] > 0), "cost shape")
    must(type(row["rss_end"]) is int and row["rss_end"] >= 0, "RSS")
    for k, n in (("prediction", events), ("learning", updates)):
        val = row[k]
        if not n:
            must(val is None, "unused timing")
            continue
        must(type(val) is dict and set(val) == {"count", "total_ms", "p50_ms", "p95_ms", "p99_ms"}
             and type(val["count"]) is int and val["count"] == n
             and all(numeric(v) for v in val.values())
             and val["p50_ms"] <= val["p95_ms"] <= val["p99_ms"] <= val["total_ms"], "timing shape")
    must(type(row["declared"]) is dict, "resource mapping")
    must(row["gpu"] is None and row["energy_j"] is None, "unavailable measurements")


def cell(row, key, ref, ledger):
    start, total, updates, inputs, _, _, scored = ref
    cm = np.zeros((4, 4), dtype=int)
    hits, phases, digest = [], {}, sha256()
    for tick, phase, label, release, fingerprint, _, _ in scored:
        raw = ledger.readline(4097)
        must(len(raw) <= 4096 and raw.endswith(b"\n"), "missing or oversized event")
        event = loads(raw.decode("utf8"))
        pred = event["prediction"]
        must(type(pred) is int and 0 <= pred < 4, "class")
        same(event, dict(key, tick=tick, score=True, phase=phase, label=label,
                         release=release, input_sha256=fingerprint, prediction=pred,
                         depth=2**((key["level"]-1)//2)), "scored evidence")
        digest.update(bytes([pred]))
        cm[label, pred] += 1
        hits.append(int(label == pred))
        phases.setdefault(phase, []).append(hits[-1])
    rates = {phase: sum(values)/len(values) for phase, values in phases.items()}
    acc = sum(rates.values())/len(rates)
    expected = dict(key, first_tick=start, events=total, updates=updates, scored=len(hits),
                    input_sha256=inputs, accuracy=acc, pooled=sum(hits)/len(hits),
                    signed=(4*acc-1)/3, phases=rates, matrix=cm.tolist(),
                    prevalence=(cm.sum(1)/len(hits)).tolist(),
                    curve=[float(chunk.mean()) for chunk in np.array_split(hits, 4)])
    must(set(row) == expected.keys() | TIMING | {"predictions_sha256", "declared", "gpu", "energy_j"},
         "cell fields")
    same({k: row[k] for k in expected}, expected, "cell replay")
    telemetry(row, total, updates)
    must(re.fullmatch("[0-9a-f]{64}", row["predictions_sha256"]), "digest form")
    if total == len(hits):
        same(row["predictions_sha256"], digest.hexdigest(), "prediction hash")
    return expected


def verify(folder, models, tracks, feedback):
    data, files = packet(folder)
    header(data, models, tracks, feedback)
    refs = {(world, track, level): item for world in range(5) for track in tracks
            for level, item in enumerate(reference(world, track, feedback), 1)}
    must(len(refs) == 60*len(tracks), "reference")
    ledger = BytesIO(files["events.jsonl"])
    results, summary = iter(data["rows"]), {}
    total = updates = scored = missing = 0
    for model in models:
        values = []
        for world in range(5):
            signed = []
            for track in tracks:
                for level in range(1, 13):
                    key = dict(world=world, model=model, level=level, track=track)
                    row = cell(next(results), key, refs[world, track, level], ledger)
                    signed.append(row["signed"])
                    total += row["events"]
                    updates += row["updates"]
                    scored += row["scored"]
                    missing += int(row["events"] != row["scored"])
            values.append(sum(signed)/len(signed))
        summary[model] = whole_world(values)
    must(not ledger.read(1), "extra events")
    same(data["summary"], summary, "world statistics")
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        (root / "events.jsonl").write_bytes(files["events.jsonl"])
        export(data, root)
        for f in ("summary.csv", "REPORT.md", "index.html"):
            must((root / f).read_bytes() == files[f], "display bytes")
    return dict(status="consistent_public_ledger", eligible=False, bns=None,
                models=models, tracks=tracks, feedback=feedback, cells=len(data["rows"]),
                scored=scored, events=total, scheduled_updates=updates, unrecorded_writes=total-scored,
                prediction_digests_checked=len(data["rows"])-missing, prediction_digests_unavailable=missing,
                unverified=["identity", "causality", "unrecorded predictions", "actual updates",
                            "resources", "timing", "resets", "environment"])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--models", required=True, help="ordered comma-separated IDs")
    cli.add_argument("--tracks", required=True, help="ordered comma-separated tracks")
    cli.add_argument("--feedback", required=True, choices=("partial", "full", "none"))
    args = cli.parse_args()
    try:
        record = verify(args.folder, args.models.split(","), args.tracks.split(","), args.feedback)
    except (OSError, KeyError, TypeError, ValueError, OverflowError, RecursionError, IndexError):
        print(json.dumps(dict(status="rejected", eligible=False, bns=None)))
        return 2
    print(json.dumps(record))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

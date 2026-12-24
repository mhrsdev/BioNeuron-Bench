"""XC2 data-only public verifier. Supply a previously recorded manifest SHA-256."""
import argparse
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sys

from bioneuron_bench.bns13 import canonical, must
from bioneuron_bench.extreme_world import LEVELS, MODEL_SEEDS, count, stream
from bioneuron_bench.nec_release import regular, safe_path

if __package__:
    from . import custom_x1a as xc1
else:
    if not sys.flags.isolated:
        raise SystemExit("Use python -I -B audit/complete_x1a.py ...")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import custom_x1a as xc1


def number(n):
    return int(n).to_bytes(4, "little")


def replay(scope, rows, scored, binary):
    """Independently serialize the ordered stream including post-decision teaching."""
    digest = sha256(b"XC2/1\n" + canonical(scope) + b"\n")
    counters = dict(resets=0, predictions=0, updates=0)
    cells = hits = cursor = 0
    for model in scope["models"]:
        for world, seed in enumerate(MODEL_SEEDS):
            for track in scope["tracks"]:
                grand = track == "grand"
                life = sum(count(level, track) for level in LEVELS)
                for level in LEVELS:
                    if not grand or level == 1:
                        t = 0
                        pending = defaultdict(list)
                        digest.update(b"R" + number(seed) + bytes([40, 4]))
                        counters["resets"] += 1
                    end = life if grand else count(level, track)
                    start, start_updates = cursor, counters["updates"]
                    for event in stream(world, level, track, scope["feedback"]):
                        p = binary[cursor]
                        must(p < 4, "invalid class byte")
                        cursor += 1
                        x = event.x.astype("<i2", copy=False).tobytes()
                        digest.update(b"P" + number(t) + x + bytes([p]))
                        if event.phase != "write":
                            row = json.loads(scored.readline(4097))
                            must(row["prediction"] == p, "scored mismatch")
                            hits += 1
                        if event.delay is not None and t + event.delay < end:
                            pending[t+event.delay].append((t, x, event.label))
                        for when, observed, y in pending.pop(t, ()):
                            digest.update(b"L" + number(t) + number(when) + observed + bytes([y]))
                            counters["updates"] += 1
                        t += 1
                    if t == end:
                        must(not pending, "outstanding labels")
                    stats = rows[cells]
                    cells += 1
                    must(stats["updates"] == counters["updates"] - start_updates and
                         stats["events"] == cursor - start and
                         stats["predictions_sha256"] == sha256(binary[start:cursor]).hexdigest(),
                         "cell digest or counts")
    must(not scored.read(1) and cells == len(rows) and cursor == len(binary), "trailing bytes")
    counters["predictions"] = cursor
    return digest.hexdigest(), counters, hits


def verify(folder, models, tracks, feedback, expect):
    root = safe_path(folder)
    must(root.is_dir() and {p.name for p in root.iterdir()} ==
         {"capture.json", "predictions.bin", "report"}, "packet layout")
    manifest = regular(safe_path(root / "capture.json"), 4096)
    must(re.fullmatch("[a-f0-9]{64}", expect) and sha256(manifest).hexdigest() == expect,
         "manifest pin")
    scope = dict(models=models, tracks=tracks, feedback=feedback)
    report = safe_path(root / "report")
    raw = regular(safe_path(report / "report.json"), xc1.LIMITS["report.json"])
    original = xc1.verify(report, models, tracks, feedback)
    data, files = xc1.packet(report)
    xc1.same(json.loads(raw), data, "stable report")
    size = original["events"]
    must(0 < size <= 12 * xc1.MIB, "limit")
    binary = regular(safe_path(root / "predictions.bin"), size)
    must(len(binary) == size, "missing prediction")
    order, counts, hits = replay(scope, data["rows"], BytesIO(files["events.jsonl"]), binary)
    must(hits == original["scored"] and counts["updates"] == original["scheduled_updates"],
         "replay counts")
    expected = dict(format="XC2/1", counts=counts, scope=scope, eligible=False,
                    chronology_sha256=order, report_sha256=sha256(raw).hexdigest(),
                    predictions_sha256=sha256(binary).hexdigest())
    must(canonical(expected) + b"\n" == manifest, "manifest mismatch")
    return dict(status="consistent_complete_public_record", eligible=False, bns=None,
                scope=scope, manifest_sha256=expect, chronology_sha256=order,
                schedule=counts, scored=hits, unscored=size-hits,
                prediction_digests_checked=original["cells"], prediction_digests_unavailable=0,
                supplemental_bytes=size+len(manifest),
                unverified=["identity", "causality", "internal learning", "timing", "resources",
                            "reset effects", "environment", "provenance"])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--models", required=True)
    cli.add_argument("--tracks", required=True)
    cli.add_argument("--feedback", choices=("none", "partial", "full"), required=True)
    cli.add_argument("--expect", required=True)
    args = cli.parse_args()
    try:
        record = verify(args.folder, args.models.split(","), args.tracks.split(","),
                        args.feedback, args.expect)
    except (OSError, ValueError, KeyError, TypeError, RecursionError, OverflowError, IndexError):
        print(json.dumps(dict(status="rejected", eligible=False, bns=None)))
        return 2
    print(json.dumps(record))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

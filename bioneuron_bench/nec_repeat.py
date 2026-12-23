"""CX3 compares two CX2 development runs as data, without importing model code."""
import argparse
from collections import deque
import gzip
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from . import nec_custom as cx
from .bns13 import canonical, digest, loads, must
from .nec_release import regular, safe_path


FIELDS = frozenset((
    "world arm tick stage kind task solvable answered correct confidence cumulative "
    "moving retention ram_bytes vram_bytes energy_j ops latency_ms budget modulation "
    "marker reason action weight_l1 state_bytes prediction target feedback answerable_seen "
    "duration_ms live_index").split())
VOLATILE = frozenset(("duration_ms", "latency_ms", "ram_bytes"))
MAX_ROWS = 257380


class Counters:
    """Rebuild trajectory indicators once the underlying feedback schedule has passed MD1."""
    def __init__(self):
        self.window = deque(maxlen=32)
        self.seen = self.hits = self.anchors = self.recalled = 0
        self.retention = None
        self.duration = 0.

    def check(self, row):
        must(type(row) is dict and row.keys() == FIELDS)
        must(type(row["action"]) is str and row["action"].strip())
        must(row["vram_bytes"] is None and row["energy_j"] is None)
        must(type(row["ram_bytes"]) is int and 0 < row["ram_bytes"] < 512*2**20)
        must(type(row["state_bytes"]) is int and row["state_bytes"] == 4096)
        dt = row["latency_ms"]
        must(type(dt) is float and 0 <= dt < 1000)
        self.duration += dt
        must(type(row["duration_ms"]) is float and row["duration_ms"] == self.duration)
        if row["kind"] == "test":
            hit = int(row["target"] is not None and row["prediction"] == row["target"])
            must(type(row["correct"]) is int and row["correct"] == hit)
            if row["target"] is not None:
                self.hits += hit
                self.seen += 1
                self.window.append(hit)
            if row["task"] == "anchor":
                self.recalled += hit
                self.anchors += 1
                if self.anchors % 32 == 0:
                    self.retention = self.recalled / 32
                    self.recalled = 0
        expected = [self.seen, self.hits / self.seen if self.seen else None,
                    sum(self.window)/len(self.window) if self.window else None, self.retention]
        must(canonical(expected) == canonical([row[k] for k in
             ("answerable_seen", "cumulative", "moving", "retention")]))
        return {k:v for k,v in row.items() if k not in VOLATILE}


def stream(path, expected_sha):
    raw = regular(safe_path(path),64*cx.LIMIT)
    must(sha256(raw).hexdigest() == expected_sha)
    counts = None
    number = 0
    with gzip.GzipFile(fileobj=BytesIO(raw), mode="rb") as data:
        while line := data.readline(4097):
            number += 1
            must(number <= MAX_ROWS and len(line) <= 4096 and line.endswith(b"\n"))
            row = loads(line)
            if row["tick"] == 0:
                if counts is not None:
                    must(counts.anchors == 288)
                counts = Counters()
            must(counts is not None)
            yield counts.check(row)
    must(number == MAX_ROWS and counts.anchors == 288)


def compare_rows(left, right):
    hashes = [sha256(), sha256()]
    first = None
    mismatches = count = 0
    for a,b in zip(left,right,strict=True):
        count += 1
        aa,bb = canonical(a),canonical(b)
        hashes[0].update(aa+b"\n")
        hashes[1].update(bb+b"\n")
        if aa != bb:
            mismatches += 1
            if first is None:
                first = {k:a[k] for k in ("world","arm","tick")}
                first["fields"] = sorted(k for k in a if canonical(a[k]) != canonical(b[k]))
    must(count > 0)
    return dict(ticks=count, mismatches=mismatches, first=first,
                digests=[h.hexdigest() for h in hashes])


def semantic_summary(obj):
    nec = obj["nec"]
    for item in nec["arms"].values():
        for stage in item["stages"]:
            for k in ("wall_ms", "rest_ms", "rss"):
                del stage[k]
    return digest(nec)


def pair(left, right):
    must(left["trace_sha256"] != right["trace_sha256"], "Duplicate evidence")
    for field in ("source_sha256","package_sha256","disclosure"):
        must(canonical(left[field]) == canonical(right[field]), "Incompatible evidence")


def receipt(folder, source):
    raw = regular(safe_path(folder/"manifest.json"),cx.LIMIT)
    signed = cx.verify(folder,source)
    manifest = loads(raw)
    disclosure = loads(regular(folder/"disclosure.json",cx.LIMIT))
    summary = loads(regular(folder/"summary.json",4*cx.LIMIT))
    must(raw == regular(safe_path(folder/"manifest.json"),cx.LIMIT))
    must(sha256(regular(folder/"summary.json",4*cx.LIMIT)).hexdigest() == manifest["files"]["summary.json"])
    must(canonical(disclosure) == canonical(summary["disclosure"]))
    return dict(manifest_sha256=sha256(raw).hexdigest(), signed=signed,
                disclosure=digest(disclosure), summary=semantic_summary(summary),
                source_sha256=manifest["source_sha256"], package_sha256=manifest["package_sha256"],
                trace_sha256=manifest["files"]["trace.jsonl.gz"])


def compare(left, right, source):
    left,right = safe_path(left),safe_path(right)
    must(not left.samefile(right))
    a,b = (receipt(root,source) for root in (left,right))
    pair(a,b)
    rows = compare_rows(stream(left/"trace.jsonl.gz",a["trace_sha256"]),
                        stream(right/"trace.jsonl.gz",b["trace_sha256"]))
    for folder, info in zip((left,right),(a,b)):
        raw = regular(safe_path(folder/"manifest.json"),cx.LIMIT)
        must(sha256(raw).hexdigest() == info["manifest_sha256"])
        must(raw == canonical(cx.manifest(folder,source,loads(raw)["configuration"]))+b"\n")
    same = rows["mismatches"] == 0 and a["summary"] == b["summary"]
    return dict(version="CX3", repeatable=same, ignored_tick_fields=sorted(VOLATILE),
                ignored_stage_fields=["rest_ms","rss","wall_ms"], rows=rows, runs=[a,b],
                scope="local development only", official=False, eligible=False, bns=None)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("left",type=Path)
    cli.add_argument("right",type=Path)
    cli.add_argument("--source",required=True,type=Path)
    cli.add_argument("--out",required=True,type=Path)
    args = cli.parse_args()
    try:
        out = safe_path(args.out.parent)/args.out.name
        must(out.suffix == ".json" and not out.exists() and not out.is_symlink())
        must(out.parent not in (safe_path(args.left),safe_path(args.right)))
        result = compare(args.left,args.right,args.source)
        cx.save(out,result)
        if result["repeatable"]:
            print("Recorded behavior matched. Local development only. No official score.")
            return 0
        print("Behavior differs. See comparison receipt.")
        return 1
    except cx.ERRORS as exc:
        print(f"Incompatible or invalid local evidence ({type(exc).__name__}).")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

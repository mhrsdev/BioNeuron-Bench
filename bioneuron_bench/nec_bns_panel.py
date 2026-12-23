"""D2 trusted-local panel adapter. No participant isolation or official eligibility."""
from collections import Counter
from functools import lru_cache
import gzip
import hashlib
import math
from pathlib import Path
import platform
import re
import sys
from time import perf_counter

import numpy as np

from .bns13 import canonical, digest, must, integer
from .nec import digest as schedule_hash, evaluate, expand
from .nec_adapter import Adapter, Constant, Reject
from .nec_world import schedule, LIMITS


VERSION = "BNS13-D2-draft"
WORLDS = tuple(range(160, 180))
ARMS = "ABCDSZR"
REST = "BDS"
SLOTS = (4, 6, 8, 10, 12)


class Sham(Adapter):
    def internal(self, kind, args):
        if kind != "rest":
            return super().internal(kind, args)
        part = slice(args[0]*16, (args[0]+1)*16)
        copy = self.weights[part].copy()
        copy += .25*(self.trace[part]-copy)
        must(np.isfinite(copy).all())
        return 64, 0.


def schedule_arm(arm):
    return {"S": "B", "Z": "A", "R": "A"}.get(arm, arm)


@lru_cache(maxsize=20)
def expected(world):
    events = schedule(world)
    anchors = {e.args: e.target for e in events if e.task == "foundation"}
    must(len(anchors) == 32)
    data = []
    for i in range(1, 6):
        stage = [e for e in events if e.stage == i and e.kind != "boundary"]
        labels = Counter(e.target for e in stage if e.kind == "test")
        keys = [(e.args, e.target) for e in stage if e.task == "anchor"]
        must(keys == sorted(anchors.items()) * (1 if i == 5 else 2))
        must(sum(e.feedback for e in stage) >= 2*SLOTS[i-1])
        data.append((len(stage), labels[0], labels[1], labels[None],
                     sum(e.feedback for e in stage)))
    return schedule_hash(events), tuple(data)


def definition():
    return dict(version=VERSION, arms=ARMS, share=.5, primary="A", limits=LIMITS,
                schedules=[(i, expected(i)[0]) for i in WORLDS])


def check_hash(token):
    must(type(token) is str and re.fullmatch("[0-9a-f]{64}", token))


def normalize(a):
    """n includes abstentions as misses. Each label has equal influence."""
    for k in ("zero", "one", "unknown"):
        must(integer(a[k]) and a[k] > 0)
    for k, suffix in (("zero", "0"), ("one", "1")):
        hit, reject = a["correct"+suffix], a["reject"+suffix]
        must(integer(hit) and integer(reject) and hit + reject <= a[k])
    must(integer(a["detected"]) and a["detected"] <= a["unknown"])
    total = a["zero"] + a["one"]
    n = total + a["unknown"]
    errors = a["brier_sum"]
    must(type(errors) in (int, float) and 0 <= errors <= n - sum(
        a[k] for k in ("reject0", "reject1", "detected")))
    q = a["correct0"]/a["zero"] + a["correct1"]/a["one"] - 1
    coverage = 1 - (a["reject0"] + a["reject1"]) / total
    detect = a["detected"] / a["unknown"]
    brier = errors / n
    discount = .5 + .25 * (coverage * detect + 1 - brier)
    return dict(accuracy=(a["correct0"]+a["correct1"])/total, balanced=(q+1)/2,
                coverage=coverage, detection=detect, brier=brier, q=q, discount=discount,
                signed=q-max(q, 0)*(1-discount))


def extract(stage, rows):
    tests = [r for r in rows if r["kind"] == "test"]
    anchors = [r["correct"] for r in tests if r["task"] == "anchor"]
    rest = [r for r in rows if r["kind"] == "rest"]
    misses = [r for r in tests if r["target"] is None]
    raw = dict(stage=stage, ticks=len(rows), unknown=len(misses),
               detected=sum(1-r["answered"] for r in misses),
               brier_sum=math.fsum((r["confidence"]-r["correct"])**2 for r in tests),
               first=sum(anchors[:32]), last=sum(anchors[-32:]),
               acquired=sum(r["correct"] for r in tests if r["task"] == "acquisition"),
               rule=sum(r["correct"] for r in tests if r["task"] == "rule"),
               feedback=sum(r["feedback"] for r in rows),
               ops=sum(r["ops"] for r in rows), rest_ops=sum(r["ops"] for r in rest),
               wall_ms=math.fsum(r["latency_ms"] for r in rows),
               rest_ms=math.fsum(r["latency_ms"] for r in rest),
               state_bytes=max(r["state_bytes"] for r in rows),
               rss=max(r["ram_bytes"] for r in rows),
               rest_l1=math.fsum(r["weight_l1"] for r in rest))
    for j, field in enumerate(("zero", "one")):
        subset = [r for r in tests if r["target"] == j]
        raw[field] = len(subset)
        raw["correct"+str(j)] = sum(r["correct"] for r in subset)
        raw["reject"+str(j)] = sum(1-r["answered"] for r in subset)
    return raw


def arm_record(rows, arm, events):
    live_keys = ("live_index", "stage", "prediction", "confidence", "ops", "weight_l1")
    live = [[r[k] for k in live_keys] for r in rows if r["kind"] != "rest"]
    for i, (r, e) in enumerate(zip(rows, expand(events, schedule_arm(arm)), strict=True)):
        must(i == r["tick"] and r["stage"] == e.stage and r["target"] == e.target
             and r["kind"] == e.kind and r["feedback"] == int(e.feedback)
             and r["task"] == e.task and r["ops"] <= r["budget"])
    stages = [extract(i, [r for r in rows if r["stage"] == i]) for i in range(1,6)]
    return dict(arm=arm, live_sha256=digest(live), stages=stages)


FIELDS = set(("stage ticks unknown detected brier_sum first last acquired rule feedback ops "
              "rest_ops wall_ms rest_ms state_bytes rss rest_l1 zero one correct0 correct1 "
              "reject0 reject1").split())


def validate_stage(a, arm, index, spec):
    must(type(a) is dict and set(a) == FIELDS)
    for key, value in a.items():
        if key in ("brier_sum", "wall_ms", "rest_ms", "rest_l1"):
            must(type(value) in (int, float) and 0 <= value <= 10**12)
        else:
            must(integer(value))
    ticks, zero, one, unknown, feedback = spec
    rest = 16 if arm in REST and index < 4 else 0
    must((a["stage"], a["ticks"], a["zero"], a["one"], a["unknown"], a["feedback"])
         == (index+1, ticks+rest, zero, one, unknown, feedback))
    must(a["rest_ops"] == rest*64 and 0 <= a["rest_ms"] <= a["wall_ms"] <= 30000)
    if not rest:
        must(a["rest_ms"] == 0)
    if not rest or arm == "S":
        must(a["rest_l1"] == 0)
    must(a["rest_ops"] <= a["ops"] <= a["rest_ops"] + ticks*LIMITS[index]
         + (64-LIMITS[index]) * int(index == 3))
    must(0 < a["state_bytes"] <= 4096 and 0 < a["rss"] < 512*2**20)
    must(max(a["first"], a["last"]) <= 32 and max(a["rule"], a["acquired"]) <= SLOTS[index])
    if index == 4:
        must(a["first"] == a["last"])
    anchor = a["first"] + (a["last"] if index < 4 else 0)
    hits = a["correct0"] + a["correct1"]
    other = zero + one - (32 if index == 4 else 64) - 2*SLOTS[index]
    must(0 <= hits-anchor-a["rule"]-a["acquired"] <= other)
    value = normalize(a)
    if arm == "Z":
        must(a["correct0"] == zero and a["correct1"] == a["reject0"] ==
             a["reject1"] == a["detected"] == 0 and value["signed"] == 0
             and a["brier_sum"] == (zero + one + unknown)/4)
    if arm == "R":
        must(a["reject0"] == zero and a["reject1"] == one
             and a["detected"] == unknown and value["signed"] == -1)
    return value


def validate(panel):
    must(type(panel) is dict)
    expected_fields = {"version","model_sha256","trace_sha256","worlds","scope","machine","seconds"}
    if panel.get("scope") != "development":
        expected_fields.add("identity")
    must(set(panel) == expected_fields)
    must(panel["version"] == VERSION and panel["scope"] in ("development", "review", "fixture"))
    for key in ("model_sha256","trace_sha256"):
        check_hash(panel[key])
    must(type(panel["seconds"]) in (float,int) and 0 < panel["seconds"] <= 240)
    machine = panel["machine"]
    must(type(machine) is dict and set(machine) == {"cpu","os","python","numpy","gpu","joules"})
    must(all(type(machine[k]) is str and 0 < len(machine[k].strip()) <= 256
             for k in ("cpu","os","python","numpy")))
    must(machine["gpu"] is None and machine["joules"] is None)
    if panel["scope"] != "development":
        identity = panel["identity"]
        must(type(identity) is dict and set(identity) == {"model","machine","profile"})
        must(all(type(item) is dict and item for item in identity.values()))
        must(panel["model_sha256"] == identity["model"].get("model_sha256"))
        must(all(k in identity["machine"] and identity["machine"][k] == machine[k]
                 for k in ("cpu","os","gpu")))
    must(type(panel["worlds"]) is list and len(panel["worlds"]) == 20)
    values = []
    for world, record in zip(WORLDS, panel["worlds"]):
        digest_expected, specs = expected(world)
        must(type(record) is dict and set(record) == {"world", "schedule", "arms"})
        must(type(record["world"]) is int and record["world"] == world
             and record["schedule"] == digest_expected)
        must(type(record["arms"]) is list and len(record["arms"]) == len(ARMS))
        row = {}
        for arm, r in zip(ARMS, record["arms"]):
            must(type(r) is dict and set(r) == {"arm", "live_sha256", "stages"})
            check_hash(r["live_sha256"])
            must(r["arm"] == arm and type(r["stages"]) is list and len(r["stages"]) == 5)
            row[arm] = [validate_stage(a, arm, i, specs[i]) for i,a in enumerate(r["stages"])]
            must(sum(a["wall_ms"] for a in r["stages"]) < 30000)
        a, s = record["arms"][0], record["arms"][4]
        must(a["live_sha256"] == s["live_sha256"])
        for active, sham in zip(a["stages"], s["stages"]):
            for k in FIELDS - {"ticks", "rest_ops", "ops", "rest_ms", "wall_ms", "rss"}:
                must(active[k] == sham[k])
            must(active["ops"] == sham["ops"]-sham["rest_ops"])
        values.append(row)
    canonical(panel)
    return values


def run_panel(out, factory, sham_factory, model_sha256):
    """Trusted D1 factories, no dynamic import. Output is development-only."""
    start = perf_counter()
    check_hash(model_sha256)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    path = out / "trace.jsonl.gz"
    records = []
    with path.open("xb") as destination, gzip.GzipFile(
            filename="", fileobj=destination, mode="wb", mtime=0, compresslevel=3) as stream:
        for world in WORLDS:
            events = schedule(world)
            arms = []
            for arm in ARMS:
                cls = {"Z":Constant, "R":Reject, "S":sham_factory}.get(arm, factory)
                rows = evaluate(events, schedule_arm(arm), world, cls)
                arms.append(arm_record(rows, arm, events))
                for row in rows:
                    row["arm"] = arm
                    row["weight_l1"] = float(row["weight_l1"])
                    stream.write(canonical(row)+b"\n")
                must(perf_counter()-start < 220, "D2 timeout")
            records.append(dict(world=world, schedule=schedule_hash(events), arms=arms))
    panel = dict(version=VERSION, model_sha256=model_sha256, worlds=records, scope="development",
                 machine=dict(cpu=platform.machine(), os=platform.system(),
                              python=sys.version.split()[0], numpy=np.__version__,
                              gpu=None, joules=None),
                 seconds=perf_counter()-start, trace_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    validate(panel)
    (out/"panel.json").write_bytes(canonical(panel)+b"\n")
    return panel

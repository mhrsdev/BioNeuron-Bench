"""Experimental, trusted-local NEC-D1. Writes fresh, paired evidence only."""
import argparse
from collections import deque
import csv
import hashlib
import json
import math
from pathlib import Path
import platform
from statistics import fmean
from time import perf_counter_ns as clock

import numpy as np
import psutil

from .engine import interval
from .nec_adapter import Adapter, Standard, Constant, Reject
from .nec_world import Event, schedule, LIMITS, STAGES
from .nec_metrics import trajectory


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(events):
    raw = json.dumps([vars(e) for e in events],separators=(",",":"),sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()


def expand(events, arm):
    for e in events:
        if e.kind=="boundary":
            if arm in ("B","D"):
                for step in range(16):
                    yield Event(e.stage,"rest","rest","rest",(step,),None,marker="rest")
        else:
            yield e


def evaluate(events, arm, world, factory=Adapter):
    model = factory()
    require(arm in ("A","B","C","D") and (model.modulation or arm in ("A","B")),
            "unsupported intervention")
    require(len(events) and 0<len(events)<=10000 and model.lifetime==0,"invalid reset")
    source = digest(events)
    require(source == digest(schedule(world)), "noncanonical or incomplete schedule")
    proc = psutil.Process()
    state = (id(model),id(model.weights),id(model.trace))
    def inspect_state():
        declared = model.buffers()
        required = sum(x.nbytes for x in (model.weights,model.trace))
        require(type(declared) is int and required<=declared<=4096,"buffer accounting")
        require(type(model.lifetime) is int and model.lifetime==active and
                state==(id(model),id(model.weights),id(model.trace)), "model discontinuity")
        return declared

    rows = []
    recent = deque(maxlen=32)
    active = correct_count = elapsed = anchors = recalled = stage_count = 0
    seen = stage = 0
    observed_retention = None
    inspect_state()
    for tick,e in enumerate(expand(events,arm)):
        if tick%64==0:
            rss = proc.memory_info().rss
            require(rss<512*2**20,"memory limit")
        if stage!=e.stage:
            require(e.stage==stage+1,"stage discontinuity")
            stage = e.stage
            stage_count = 0
        live = e.kind not in ("rest","fault")
        dose = .5 if arm in ("C","D") and live and stage>1 and stage_count<24 else 0.
        budget = LIMITS[stage-1] if live else 64
        pred = hit = solvable = answered = confidence = None
        effect = 0.
        before = clock()
        if live:
            pred,confidence,ops,action = model.observe(e.op,e.args,budget)
            stage_count += 1
            active += 1
            require(pred is None or (type(pred) is int and pred in (0,1)), "invalid response")
            require(0<=confidence<=1 and (pred is not None or confidence==0.),"confidence")
            if e.kind=="test":
                solvable = int(e.target is not None)
                answered = int(pred is not None)
                hit = int(solvable and pred==e.target)
                if solvable:
                    correct_count += hit
                    recent.append(hit)
                    seen += 1
                if e.task=="anchor":
                    if anchors%32==0:
                        recalled = 0
                    recalled += hit
                    anchors += 1
                    if anchors%32==0:
                        observed_retention = recalled/32
            inspect_state()
            require(type(ops) is int and 0<=ops<=budget,"invalid prediction cost")
            if e.feedback:
                require(e.target in (0,1),"feedback outside knowledge")
                extra,effect = model.update(e.op,e.args,e.target,dose)
                require(type(extra) is int and extra>=0,'invalid update cost')
                ops += extra
        else:
            ops,effect = model.internal(e.kind,e.args)
            action = e.kind
        dt = (clock()-before)/1e6
        elapsed += dt
        require(dt<1000 and elapsed<30000 and 0<=ops<=budget and type(ops) is int,
                "timing or operation limit")
        require(model.lifetime==active and state==(id(model),id(model.weights),id(model.trace)),
                "model discontinuity")
        require(math.isfinite(effect) and np.isfinite(model.weights).all() and
                np.isfinite(model.trace).all(),"numeric fault")
        rows.append(dict(world=world,arm=arm,tick=tick,stage=stage,kind=e.kind,
                         task=e.task,solvable=solvable,answered=answered,correct=hit,
                         confidence=confidence,cumulative=correct_count/seen if seen else None,
                         moving=sum(recent)/len(recent) if recent else None,
                         retention=observed_retention,ram_bytes=rss,vram_bytes=None,
                         energy_j=None,ops=ops,latency_ms=dt,budget=budget,
                         modulation=dose,marker=e.marker,reason=e.reason,action=action,
                         weight_l1=float(effect),state_bytes=inspect_state(),prediction=pred,
                         target=e.target,feedback=int(e.feedback),answerable_seen=seen,
                         duration_ms=elapsed,live_index=active))
    require(stage==5 and anchors==288 and len(rows)==len(events)-4+
            (64 if arm in ("B","D") else 0),"incomplete")
    require(source==digest(events),"schedule changed")
    require(len(rows)<11000 and model.buffers()<=4096,"state limit")
    return rows


FIELDS = ("candidate","accuracy","retention","coverage","latency_ms","ops","tests",
          "answer_count","solvable","unknown","overall_coverage","false_rejection",
          "unsolvable_detection","confidence","learning","acquisition_change","rule_accuracy",
          "block_sd","forgetting","wasted_ms","managed_ms","weight_l1","rest_ms","rest_ops",
          "state_bytes","sampled_rss","brier","recall_initial")


def mean_metrics(records):
    out = {key:fmean(r[key] for r in records) for key in FIELDS}
    for key in ("selective_accuracy","answered_brier"):
        good = [r[key] for r in records if r[key] is not None]
        out[key] = fmean(good) if good else None
    out["components"] = {key:fmean(r["components"][key] for r in records)
                         for key in records[0]["components"]}
    return out


def aggregate(records):
    out = mean_metrics(records)
    out["stages"] = [dict(stage=i+1,name=name,
                          **mean_metrics([r["stages"][i] for r in records]))
                     for i,name in enumerate(STAGES)]
    acc = [s["accuracy"] for s in out["stages"]]
    out.update(candidate_interval=interval([r["candidate"] for r in records]),
               best_stage=acc.index(max(acc))+1,worst_stage=acc.index(min(acc))+1,
               final_decline=acc[0]-acc[-1],recovery_change=acc[-1]-acc[-2],
               interference_change=acc[2]-acc[1])
    return out


def contrast(results, field="candidate"):
    values = {k:np.array([r[field] for r in records]) for k,records in results.items()}
    a,b = values["A"],values["B"]
    if "D" not in values:
        return dict(rest=interval(b-a),modulation=None,interaction=None)
    c,d = values["C"],values["D"]
    return dict(rest=interval((b-a+d-c)/2),modulation=interval((c-a+d-b)/2),
                interaction=interval(d-c-b+a))


def run(out, standard=False):
    out = Path(out)
    out.mkdir(exist_ok=False,parents=True)
    start = clock()
    results = {k:[] for k in ("AB" if standard else "ABCD")}
    controls = {"reject":[], "constant":[]}
    hashes = []
    adapter = Standard if standard else Adapter
    writer = None
    with (out/"trace.csv").open("x",encoding="utf8",newline="") as f:
        for world in range(20):
            events = schedule(world)
            hashes.append(digest(events))
            for arm in results:
                rows = evaluate(events, arm, world, adapter)
                results[arm].append(trajectory(rows))
                if writer is None:
                    writer = csv.DictWriter(f, fieldnames=list(rows[0]),lineterminator="\n")
                    writer.writeheader()
                writer.writerows(rows)
            for name, factory in (("reject",Reject),("constant",Constant)):
                control = trajectory(evaluate(events,"A",world,factory))
                controls[name].append(mean_metrics([control]))
            require((clock()-start)<180*10**9, "panel watchdog")
    require(all(c["candidate"]==0 for c in controls["reject"]), "rejection gate")
    require(len(set(hashes))==20,"world repeats")
    evidence = dict(worlds=results,controls=controls,schedules=hashes)
    blob = json.dumps(evidence,separators=(",",":"),allow_nan=False).encode()+b"\n"
    (out/"worlds.json").write_bytes(blob)
    with (out/"trace.csv").open("rb") as file:
        receipt = hashlib.sha256()
        for data in iter(lambda:file.read(2**20),b""):
            receipt.update(data)
    summary = dict(version="NEC-D1",model=adapter.__name__,official=False,score=None,
                   status="experimental",world_count=20,
                   arms={k:aggregate(v) for k,v in results.items()},
                   effects=contrast(results),accuracy_effects=contrast(results,"accuracy"),
                   controls={k:mean_metrics(v) for k,v in controls.items()},
                   trace_sha256=receipt.hexdigest(),worlds_sha256=hashlib.sha256(blob).hexdigest(),
                   hardware=dict(os=platform.system(),architecture=platform.machine(),
                                 python=platform.python_version(),numpy=np.__version__,
                                 device="CPU",overclock="fixed stage limits"),
                   unsupported=["vram","energy","neuron_activity","spikes","structural_changes"]+
                   (["modulation"] if standard else []),seconds=(clock()-start)*1e-9)
    (out/"summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n",
                                    encoding="utf8",newline="\n")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",required=True,type=Path)
    parser.add_argument("--standard",action="store_true")
    args = parser.parse_args()
    run(args.out,args.standard)

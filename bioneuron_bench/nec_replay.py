"""AC1 trusted-local mechanism control. No scoring integration."""
import argparse
from itertools import product
import json
from hashlib import sha256
import math
import sys
import time

import numpy as np

from .engine import interval
from .nec import digest, evaluate, expand
from .nec_adapter import Adapter
from .nec_world import schedule


ARMS = tuple(x+y for x,y in product("IER", "SBP"))


def require(value):
    if not value:
        raise ValueError("AC1 check failed")


class TraceStudy(Adapter):
    def __init__(self, arm):
        super().__init__()
        require(arm in ARMS)
        self.arm = arm
        self.after = False

    def internal(self, kind, args):
        if kind == "fault":
            require(not self.after and len(set(args)) == len(args) == 8)
            self.after = True
            cost, change = super().internal(kind,args)
            index = list(args)
            values = self.trace[index]
            if self.arm[0] == "R":
                values = np.roll(values,1)
            elif self.arm[0] == "E":
                values.fill(0)
            self.trace[index] = values
            return cost + 2*len(index), change
        if not self.after:
            return super().internal(kind,args)
        require(kind == "rest")
        part = slice(16*args[0],16*(args[0]+1))
        before = self.weights[part].copy()
        gain = 1. if self.arm[1] == "P" else .25
        updated = before + gain*(self.trace[part]-before)
        if self.arm[1] != "S":
            self.weights[part] = updated
        return 64, float(abs(self.weights[part]-before).sum())


def storage(model):
    expected = {"arm", "after", "weights", "trace", "pulse", "shift", "lifetime"}
    require(set(vars(model)) == expected)
    require(model.weights.flags.owndata and model.trace.flags.owndata)
    items = [model, vars(model), *vars(model).values()]
    sizes = {id(v):sys.getsizeof(v) for v in items}
    return dict(weights=model.weights.nbytes, trace=model.trace.nbytes,
                python_shallow_unique=sum(sizes.values()),
                fields={k:sys.getsizeof(v) for k,v in vars(model).items()},
                dictionary=sys.getsizeof(vars(model)), instance=sys.getsizeof(model))


def design(events):
    taught = [e for e in events if e.feedback and e.op == "read" and e.args[0]<32]
    require(len(taught) == 32 and all(e.stage == 1 and e.task=="foundation" for e in taught))
    labels = dict((e.args[0],e.target) for e in taught)
    require(sorted(labels) == list(range(32)))
    fault, = (e for e in events if e.kind=="fault")
    require(fault.stage == 4 and len(set(fault.args))==8 and set(fault.args) <= labels.keys())
    return labels, fault.args


def counts(keys, probe, labels):
    hit = sum(probe[k] == labels[k] for k in keys)
    missing = sum(probe[k] is None for k in keys)
    return dict(correct=hit, wrong=len(keys)-hit-missing, abstain=missing)


def audit(rows, expanded, model, labels, damaged):
    hidden = [int(model.trace[k]) for k in damaged]
    actual = [2*labels[k]-1 for k in damaged]
    expected = {"I":actual, "E":[0]*8, "R":actual[-1:]+actual[:-1]}[model.arm[0]]
    require(hidden == expected and all(model.trace[k] == v for k,v in zip(damaged,hidden)))
    controls = sorted(set(labels)-set(damaged))
    require(all(model.trace[k] == 2*labels[k]-1 for k in controls))
    phases = {(4,"pre_rest"):"pre", (4,"post_rest"):"post", (5,"probe"):"final"}
    probes = {s:{} for s in phases.values()}
    confidence = {s:{} for s in probes}
    before, other = [], []
    pre = True
    for e,r in zip(expanded,rows,strict=True):
        require(e.target == r["target"] and r["feedback"] == int(e.feedback))
        if e.stage == 4 and e.kind == "rest":
            pre = False
        if pre:
            before.append([r[k] for k in ("tick","prediction","confidence","ops","weight_l1")])
        if e.stage >= 4 and e.task=="anchor":
            phase = phases[e.stage,e.marker]
            key, = e.args
            require(key not in probes[phase] and e.target == labels[key])
            probes[phase][key] = r["prediction"]
            confidence[phase][key] = r["confidence"]
        if e.stage == 5 and e.kind == "test" and e.task != "anchor" and e.target is not None:
            other.append(r["correct"])
    require(other and all(sorted(probe) == list(range(32)) for probe in probes.values()))
    summaries = {}
    for phase,p in probes.items():
        known = [k for k in damaged if model.trace[k] != 0]
        summaries[phase] = dict(affected=counts(damaged,p,labels),
                                other=counts(controls,p,labels),
                                affected_predictions=[p[k] for k in damaged],
                                all_predictions=[p[k] for k in range(32)],
                                affected_confidence=[confidence[phase][k] for k in damaged],
                                trace_match=sum(p[k]==int(model.trace[k]>0) for k in known),
                                trace_defined=len(known))
    rest = [r for r in rows if r["kind"]=="rest"]
    fault, = (r for r in rows if r["kind"]=="fault")
    require(fault["ops"]==24 and len(rest)==64 and all(r["ops"]==64 for r in rest))
    require(model.lifetime==len(rows)-65 and model.after)
    return dict(probes=summaries, final_weights=[float(model.weights[k]) for k in damaged],
                trace=hidden, trace_matches_label=sum(v==t for v,t in zip(hidden,actual)),
                exact_nonzero=int(sum(model.trace[k]!=0 and model.weights[k]==model.trace[k]
                                  for k in damaged)),
                exact_zero=int(sum(model.trace[k]==model.weights[k]==0 for k in damaged)),
                other_final_correct=sum(other), other_final_total=len(other),
                before_sha256=sha256(json.dumps(before,separators=(",",":")).encode()).hexdigest(),
                ticks=len(rows), live=model.lifetime, state=storage(model),
                sampled_rss=max(r["ram_bytes"] for r in rows),
                operations=sum(r["ops"] for r in rows), rest_operations=4096,
                fault_operations=fault["ops"], managed_ms=rows[-1]["duration_ms"],
                rest_ms=math.fsum(r["latency_ms"] for r in rest))


def world(i):
    events = schedule(i)
    expanded = list(expand(events,"B"))
    labels, damaged = design(events)
    arms = {}
    for arm in ARMS:
        model = TraceStudy(arm)
        rows = evaluate(events, "B", i, lambda: model)
        arms[arm] = audit(rows, expanded, model, labels, damaged)
    require(len({r["before_sha256"] for r in arms.values()})==1)
    agreement = {}
    for trace in "IER":
        left = arms[trace+"B"]["probes"]
        right = arms[trace+"P"]["probes"]
        agreement[trace] = {
            phase:sum(a==b for a,b in zip(left[phase]["all_predictions"],
                                          right[phase]["all_predictions"]))
            for phase in ("post","final")}
    return dict(world=i, schedule_sha256=digest(events), damaged=damaged,
                affected_labels=[labels[k] for k in damaged], arms=arms,
                agreement_B_P=agreement)


def contrasts(records, phase):
    hit = {k:np.array([w["arms"][k]["probes"][phase]["affected"]["correct"]/8
                       for w in records]) for k in ARMS}
    out = {a+"-"+b:interval(hit[a]-hit[b]) for a,b in
           (("IB","EB"),("IB","RB"),("IB","IS"),("IB","IP"),("RB","RP"))}
    out["interaction"] = interval((hit["IB"]-hit["IS"])-(hit["EB"]-hit["ES"]))
    return out


def run():
    start = time.perf_counter()
    records = []
    for i in range(180,200):
        records.append(world(i))
        require(time.perf_counter()-start < 220)
    return dict(study="AC1", worlds=records, energy_j=None,
                contrasts={phase:contrasts(records,phase) for phase in ("post","final")},
                seconds=time.perf_counter()-start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    result = run()
    with open(args.out,"x",encoding="utf8",newline="\n") as file:
        json.dump(result,file,sort_keys=True,separators=(",",":"),allow_nan=False)
        file.write("\n")

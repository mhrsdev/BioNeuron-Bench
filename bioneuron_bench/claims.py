"""Public falsification exercises. No claim passes on synthetic evidence alone."""
import argparse
import csv
import json
from functools import partial
from pathlib import Path

import numpy as np

from .baselines import REGISTRY
from .engine import interval, run
from .extensions import interference, stress
from .science import dendritic_control, toy_branches


STATUSES = ("Unverified","Partially Supported","Verified Within Tested Conditions",
            "Contradicted","Inconclusive")
PROBES = (
    ("Cold start","initial"),
    ("Online learning without pretraining","feedback"),
    ("Lifelong learning","interference"),
    ("Forgetting resistance","interference"),
    ("Dendritic nonlinearity","branch_pair"),
    ("Spine integration","branch_pair"),
    ("Dynamic threshold","threshold"),
    ("Biological generalization","external_specimen"),
    ("Single-neuron capacity","unit_inventory"),
    ("Equal-budget intelligence","matched_resources"),
)


def threshold_control(simulate):
    """Matched input impulses given a simulator that exposes voltage, spikes and threshold."""
    rows = []
    for gap in (2,8,32):
        stimulus = np.zeros(64)
        stimulus[[8,8+gap]] = 1.1
        for adaptive in (False,True):
            v,spikes,theta = map(np.asarray,simulate(stimulus.copy(),adaptive))
            if v.shape!=stimulus.shape or spikes.shape!=v.shape or theta.shape!=v.shape:
                raise ValueError("expected aligned traces")
            if not np.isfinite([v,spikes,theta]).all() or not np.isin(spikes,[0,1]).all():
                raise ValueError("invalid traces")
            rows.append(dict(adaptive=adaptive,gap_steps=gap,count=int(spikes.sum()),
                             first_threshold=float(theta[8]),second_threshold=float(theta[8+gap]),
                             second_event=int(spikes[8+gap])))
    return rows


def toy_threshold(x,adaptive):
    v = np.zeros_like(x)
    threshold = np.ones_like(x)
    events = np.zeros_like(x)
    for i,current in enumerate(x):
        if i:
            threshold[i] += .8*(threshold[i-1]-1)+(.5*events[i-1] if adaptive else 0.)
        v[i] = .75*v[i-1]+current
        events[i] = v[i]>=threshold[i]
        if events[i]:
            v[i] = 0.
    return v,events,threshold


def paired_initial(factory):
    arms = [run(factory,axes=["online"],levels=[1],feedback=f)["results"] for f in (True,False)]
    pairs = []
    for a,b in zip(*arms):
        if (a["status"]!="tested" or b["status"]!="tested" or a["stream_hash"]!=b["stream_hash"]
                or a["rows"][0][2]!=b["rows"][0][2]):
            raise ValueError("failed cell, different inputs or nonreproducible reset")
        pairs.append(dict(data_seed=a["data_seed"],model_seed=a["model_seed"],
                          first_correct=int(a["rows"][0][2]==a["rows"][0][3]),
                          labeled=a["balanced_accuracy"],unlabeled=b["balanced_accuracy"],
                          delta_pp=100*(a["balanced_accuracy"]-b["balanced_accuracy"])))
    return dict(pairs=pairs,delta_pp=interval([p["delta_pp"] for p in pairs]))


def suite(name,directory):
    root = Path(directory)
    root.mkdir(parents=True,exist_ok=False)
    factory = REGISTRY[name]
    claims = [dict(claim=c,protocol=p,status="Inconclusive" if i<4 else "Unverified")
              for i,(c,p) in enumerate(PROBES)]
    result = dict(model=name,official=False,claims=claims,feedback=paired_initial(factory),
                  calibration_only=dict(linear=dendritic_control(toy_branches),
                      nonlinear=dendritic_control(partial(toy_branches,nonlinear=True)),
                      threshold=threshold_control(toy_threshold)),
                  interference={},content_stress=stress(factory))
    with (root/"retention.csv").open("w",encoding="utf8",newline="") as fp:
        out = csv.writer(fp)
        out.writerow(["tasks","seed_index","task_index","initial","final","loss_pp"])
        for n in (10,100,1000):
            obj = interference(factory,n)
            result["interference"][n] = obj["summary"]
            (root/f"tasks-{n}.json").write_text(json.dumps(obj,allow_nan=False),encoding="utf8")
            for i,r in enumerate(obj["runs"]):
                for j,t in enumerate(r["observations"]):
                    out.writerow([n,i,j,t["initial"],t["final"],t["loss_pp"]])
    (root/"claims.json").write_text(json.dumps(result,allow_nan=False),encoding="utf8")
    return result


if __name__=="__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--model",required=True,choices=sorted(REGISTRY))
    cli.add_argument("--out",required=True)
    args = cli.parse_args()
    report = suite(args.model,args.out)
    print(json.dumps(report["interference"],indent=2))

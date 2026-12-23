"""Reconstruct the NEC-D1 example from local trial CSV, without importing the runner."""
import csv
from hashlib import sha256
from itertools import groupby
import json
import math
from pathlib import Path
from statistics import mean, pstdev
import sys
import numpy as np


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def close(x, y):
    require(math.isclose(x, y, rel_tol=1e-11, abs_tol=1e-9), (x, y))


def hit(r):
    answer = r["prediction"]
    require(answer in {"", "0", "1"} and r["target"] in {"", "0", "1"}, "binary")
    require(bool(answer) == bool(int(r["answered"])), "abstention")
    require(bool(r["target"]) == bool(int(r["solvable"])), "target")
    require(0 <= float(r["confidence"]) <= 1, "confidence")
    right = int(bool(answer) and answer == r["target"])
    require(right == int(r["correct"]), "result")
    return right


def measure(rows, report):
    probes = [r for r in rows if r["kind"] == "test"]
    values = [hit(r) for r in probes if r["target"]]
    anchors = [hit(r) for r in probes if r["task"] == "anchor"]
    def quality(rate):
        return max(rate * 2 - 1, 0)
    def accuracy(task):
        return mean(hit(r) for r in probes if r["task"] == task)
    a = mean(values)
    gain = quality(a)
    rejection = mean(not r["prediction"] for r in probes if not r["target"])
    coverage = mean(bool(r["prediction"]) for r in probes if r["target"])
    risk = mean((hit(r)-float(r["confidence"]))**2 for r in probes)
    scatter = pstdev(mean(values[i:i+32]) for i in range(0,len(values),32))
    ops = sum(int(r["ops"]) for r in rows)
    require(all(0 <= int(r["ops"]) <= int(r["budget"]) for r in rows), "budget")
    size = max(int(r["state_bytes"]) for r in rows)
    keep = mean(anchors[-32:])
    loss = mean(anchors[:32]) - keep
    held = min(gain, quality(keep))
    expected = dict(
        stability=15000*gain*max(0,1-2*scatter),
        efficiency=8000*gain*len(probes)*16/(16*len(probes)+ops),
        accuracy=20000*gain, recovery=5000*held*(1-max(0,loss)),
        uncertainty=10000*gain*rejection*coverage*(1-risk),
        completion=3000*gain, resources=4000*gain*4096/max(4096,size),
        retention=15000*held, learning=10000*min(gain,quality(accuracy("acquisition"))),
        adaptability=10000*min(gain,quality(accuracy("rule"))))
    require(expected.keys() == report["components"].keys(), "component set")
    for k,v in expected.items():
        close(v,report["components"][k])
    total = sum(expected.values())
    for k,v in dict(ops=ops, candidate=total, accuracy=a, brier=risk, forgetting=loss,
                    tests=len(probes), coverage=coverage, state_bytes=size).items():
        close(v,report[k])
    return total,a


def clock(rows, arm):
    exposures = 0
    for i in range(1,6):
        stage = [r for r in rows if int(r["stage"])==i]
        anchors = [r for r in stage if r["task"]=="anchor"]
        require(len(anchors)==(32 if i==5 else 64), "probes")
        require(all(r["feedback"]=="0" for r in anchors), "feedback leakage")
        meter = 0
        rest = 0
        for r in stage:
            require(int(r["stage"])==i, "stage")
            live = r["kind"] not in ("fault","rest")
            dose = .5 if live and arm in "CD" and i>1 and meter<24 else 0
            close(dose,float(r["modulation"]))
            if r["kind"]=="rest":
                require(not r["prediction"] and not r["target"] and r["feedback"]=="0", "rest leak")
                rest+=1
            if live:
                meter+=1
                exposures+=1
            require(exposures==int(r["live_index"]), "interruption")
        require(rest==(16 if i<5 and arm in "BD" else 0), "rest schedule")
    require([int(r["stage"]) for r in rows]==sorted(int(r["stage"]) for r in rows),"order")


def check(root):
    def read(name):
        return json.loads((root/name).read_bytes())
    s, w = read("summary.json"), read("worlds.json")["worlds"]
    require(s["official"] is False and s["score"] is None, "unofficial only")
    for name in ("trace","worlds"):
        path = root/("trace.csv" if name == "trace" else "worlds.json")
        require(sha256(path.read_bytes()).hexdigest()==s[name+"_sha256"], "file digest")
    results, originals = {}, {}
    arms = "ABCD" if "D" in w else "AB"
    require(s["world_count"]==20 and set(w)==set(arms), "incomplete")
    with (root/"trace.csv").open(newline="",encoding="utf8") as f:
        key = lambda r:(int(r["world"]),r["arm"])
        for (world,arm), group in groupby(csv.DictReader(f), key):
            rows = list(group)
            require((world,arm) not in results and world in range(20), "replicate")
            require([int(r["tick"]) for r in rows] == list(range(len(rows))), "clock")
            clock(rows,arm)
            shared = [(r["stage"],r["task"],r["kind"],r["target"],r["feedback"],r["reason"])
                      for r in rows if r["kind"] != "rest"]
            require(originals.setdefault(world,shared) == shared, "schedule drift")
            require(sum(r["kind"]=="rest" for r in rows)==(64 if arm in "BD" else 0), "rest")
            if arm in "AB":
                require(not any(float(r["modulation"]) for r in rows), "unexpected signal")
            report = w[arm][world]
            results[world,arm] = measure(rows,report)
            require(len(report["stages"])==5, "stage count")
            for i, stage in enumerate(report["stages"],1):
                measure([r for r in rows if r["stage"]==str(i)],stage)
    keys = [(i,k) for i in range(20) for k in arms]
    require(set(keys)==results.keys(), "coverage")
    matrix = np.array([results[k] for k in keys]).reshape(20,len(arms),2)
    indices = np.random.default_rng(271828).integers(20,size=(10000,20))
    for column, field in enumerate(("candidate","accuracy")):
        for j,arm in enumerate(arms):
            close(matrix[:,j,column].mean(),s["arms"][arm][field])
        effects = s["effects" if not column else "accuracy_effects"]
        for name,weights in (("rest",[-.5,.5,-.5,.5]),("modulation",[-.5,-.5,.5,.5]),
                             ("interaction",[1,-1,-1,1])):
            if len(arms)==2:
                if name!="rest":
                    require(effects[name] is None,"unsupported comparison")
                    continue
                weights = [-1,1]
            contrast = matrix[:,:,column] @ weights
            estimates = np.sort(contrast[indices].mean(1))
            close(effects[name]["mean"], contrast.mean())
            close(effects[name]["low"],.025*estimates[249]+.975*estimates[250])
            close(effects[name]["high"],.975*estimates[9749]+.025*estimates[9750])
    print(len(results), "trajectories, 5 stages each and paired contrasts verified")


if __name__ == "__main__":
    check(Path(sys.argv[1]))

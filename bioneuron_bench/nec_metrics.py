"""NEC-D1 descriptive scoring and safety gates."""
from collections import defaultdict
from statistics import fmean
import numpy as np


def q(x):
    if not 0<=x<=1:
        raise ValueError("rate outside [0,1]")
    return max(0.,2*x-1)


def parts(a,sd,first,last,learn,adapt,detect,cover,brier,ops,n,size):
    if n<=0 or size<0 or sd<0 or ops<0:
        raise ValueError("inconsistent counts")
    for x in (first,last,learn,adapt,detect,cover,brier):
        q(x)
    g = q(a)
    return dict(accuracy=20000*g,
                stability=15000*g*max(0.,1-2*sd),
                retention=15000*min(g,q(last)),
                learning=10000*min(g,q(learn)),
                uncertainty=10000*g*detect*cover*(1-brier),
                adaptability=10000*min(g,q(adapt)),
                efficiency=8000*g/(1+ops/(16*n)),
                recovery=5000*min(g,q(last))*(1-max(0.,first-last)),
                resources=4000*g*min(1.,4096/max(1,size)),
                completion=3000*g)


def rate(events, field="correct"):
    if not events:
        raise ValueError("mandatory subset empty")
    return fmean(e[field] for e in events)


def calibration(events):
    if not events:
        return None
    return fmean((r["confidence"]-r["correct"])**2 for r in events)


def score(rows):
    tests = [r for r in rows if r["kind"]=="test"]
    valid = [r for r in tests if r["solvable"]]
    unknown = [r for r in tests if not r["solvable"]]
    answered = [r for r in tests if r["answered"]]
    anchors = [r for r in valid if r["task"]=="anchor"]
    if len(anchors)<32:
        raise ValueError("incomplete anchor probes")
    first,last = rate(anchors[:32]),rate(anchors[-32:])
    tasks = defaultdict(list)
    reasons = defaultdict(list)
    for r in tests:
        tasks[r["task"]].append(r)
        reasons[r["reason"] or "ordinary"].append(r)
    learn = rate(tasks["acquisition"])
    adapt = rate(tasks["rule"])
    a = rate(valid)
    detection = 1-rate(unknown,"answered")
    coverage = rate(valid,"answered")
    blocks = [rate(valid[i:i+32]) for i in range(0,len(valid),32)]
    sd = float(np.std(blocks))
    ops = sum(r["ops"] for r in rows)
    size = max(r["state_bytes"] for r in rows)
    brier = calibration(tests)
    components = parts(a,sd,first,last,learn,adapt,detection,coverage,brier,ops,len(tests),size)
    curve = []
    for threshold in (0,.5,.6,.7,.8,.9,.95,1.):
        keep = [r for r in answered if r["confidence"]>=threshold]
        curve.append(dict(threshold=threshold,n=len(keep),coverage=len(keep)/len(tests),
                          risk=1-rate(keep) if keep else None))
    return dict(candidate=sum(components.values()),components=components,
                accuracy=a,coverage=coverage,selective_accuracy=rate(answered) if answered else None,
                solvable=len(valid),tests=len(tests),answer_count=len(answered),unknown=len(unknown),
                overall_coverage=len(answered)/len(tests),false_rejection=1-coverage,
                answered_brier=calibration(answered),brier=brier,unsolvable_detection=detection,
                confidence=rate(tests,"confidence"),risk_curve=curve,
                recall_initial=first,retention=last,forgetting=first-last,
                learning=learn,acquisition_change=learn-rate(tasks["online"]),
                rule_accuracy=adapt,block_sd=sd,
                latency_ms=rate(tests,"latency_ms"),
                latency_p95_p99_ms=np.percentile([r["latency_ms"] for r in tests],[95,99]).tolist(),
                wasted_ms=sum(r["latency_ms"] for r in unknown),
                managed_ms=sum(r["latency_ms"] for r in rows),
                rest_ms=sum(r["latency_ms"] for r in rows if r["kind"]=="rest"),
                rest_ops=sum(r["ops"] for r in rows if r["kind"]=="rest"),
                weight_l1=sum(r["weight_l1"] for r in rows),ops=ops,state_bytes=size,
                sampled_rss=max(r["ram_bytes"] for r in rows),
                tasks={k:dict(count=len(v),correct=sum(e["correct"] for e in v),
                              solvable=sum(e["solvable"] for e in v)) for k,v in tasks.items()},
                reasons={k:dict(count=len(v),rejected=sum(1-r["answered"] for r in v),
                                correct=sum(e["correct"] for e in v)) for k,v in reasons.items()})


def trajectory(rows):
    result = score(rows)
    stages = []
    for stage in range(1,6):
        subset = [r for r in rows if r["stage"]==stage]
        stages.append(dict(stage=stage,**score(subset)))
    a = [s["accuracy"] for s in stages]
    result.update(stages=stages,best_stage=a.index(max(a))+1,worst_stage=a.index(min(a))+1,
                  final_decline=a[0]-a[-1],interference_change=a[2]-a[1],
                  recovery_change=a[4]-a[3],latency_change_ms=stages[-1]["latency_ms"]-
                  stages[0]["latency_ms"])
    return result

"""Unratified D2 integration. No participant score or award path."""
import argparse
from hashlib import sha256
from importlib.resources import files
import math
from pathlib import Path

import numpy as np

from . import bns13 as base
from .engine import interval
from .nec_adapter import Adapter
from .nec_bns_panel import (ARMS, VERSION, WORLDS, Sham, definition, run_panel, validate)


def blend(original, nec, share=.5):
    base.must(len(original) == len(nec) == 5 and 0 <= share <= 1)
    base.must(all(-1 <= a <= 1 for seq in (original, nec) for a in seq))
    return [(1-share)*x + share*y for x,y in zip(original, nec)]


def sensitivity():
    rows = []
    for n, weak in [(-1,False), (0,False), (.6,False), (1,False), (1,True)]:
        for share in (0,.25,.5,.75,1):
            s = blend([.6]*5, [n]*5, share)[0]
            profile = dict.fromkeys(base.PLAN, .7)
            if weak:
                profile["robustness"] = .05
            profile["grand"] = max(0.,s)
            rows.append(dict(nec=n, share=share, weak=weak, grand_signed=s,
                             **base.totals(profile)))
    return rows


def coverage(panel):
    """Incomplete schedules never authorize aggregates. Malformed evidence fails closed."""
    if panel is None:
        return ["no NEC receipt"]
    base.must(isinstance(panel, dict))
    if panel.get("unsupported") or panel.get("failed"):
        return ["unsupported or failed NEC condition"]
    cases = panel.get("worlds", [])
    base.must(type(cases) is list)
    if len(cases) < len(WORLDS):
        return ["missing NEC worlds"]
    for world in cases:
        arms = world.get("arms", [])
        base.must(type(arms) is list)
        if len(arms) < len(ARMS):
            return ["missing NEC arms"]
        for arm in arms:
            stages = arm.get("stages", [])
            base.must(type(stages) is list)
            if len(stages) < 5:
                return ["missing NEC stages"]
    return []


def summarize(panel):
    data = validate(panel)
    summaries, means = {}, {}
    for i, arm in enumerate(ARMS):
        stage_records = [w["arms"][i]["stages"] for w in panel["worlds"]]
        fields = list(data[0][arm][0]) + [
            "zero","one","unknown","correct0","correct1","reject0","reject1","detected",
            "acquired","rule","first","last","wall_ms","rest_ms","rest_ops","ops",
            "state_bytes","rss","rest_l1"]
        stages = []
        for j in range(5):
            merged = [{**raw[j], **w[arm][j]} for w, raw in zip(data,stage_records)]
            averages = {k:math.fsum(x[k] for x in merged)/20 for k in fields}
            stages.append(dict(stage=j+1, **averages,
                               signed_interval=interval([x["signed"] for x in merged])))
        values = np.array([math.fsum(s["signed"] for s in row[arm])/5 for row in data])
        means[arm] = values
        summaries[arm] = dict(stages=stages, signed=interval(values),
                              recovery=interval([(r[4]["last"]-r[3]["last"])/32 for r in stage_records]),
                              initial_to_final=interval([(r[4]["last"]-r[0]["first"])/32
                                                         for r in stage_records]))
    a,b,c,d,s = (means[k] for k in ARMS[:5])
    return dict(arms=summaries, groups=[math.fsum(a[i::5])/4 for i in range(5)],
                contrasts={k:interval(v) for k,v in
                           (("B-A",b-a), ("B-S",b-s), ("S-A",s-a), ("C-A",c-a),
                            ("D-C-B+A",d-c-b+a))})


def link(precommit, panel):
    """Expected commitment content. Independent custody is out of scope."""
    return dict(version=VERSION, definition_sha256=base.digest(definition()),
                d1_plan_sha256=base.digest(precommit), model_sha256=panel["model_sha256"],
                machine_sha256=base.digest(panel["machine"]), scope=panel["scope"],
                identity_sha256=base.digest(panel.get("identity")))


def receipt(plan, panel, submission, review):
    return dict(plan_sha256=base.digest(plan), trace_sha256=panel["trace_sha256"],
                panel_sha256=base.digest(panel), submission_sha256=base.digest(submission),
                metadata_sha256=base.digest(submission["metadata"]), review_sha256=base.digest(review))


def combine(categories, nec):
    """Arithmetic only on already validated, complete D1 results."""
    original = categories["grand"]["worlds"]
    mixed = blend(original, nec)
    draw = np.random.default_rng(271828).integers(0,5,(10000,5))
    stats, signed_draw = {}, {}
    for category, (weight, domain, _) in base.PLAN.items():
        values = mixed if category == "grand" else categories[category]["worlds"]
        signed = math.fsum(values)/5
        value = min(1., max(0., signed))
        samples = np.array(values)[draw].mean(axis=1)
        signed_draw[category] = samples
        stats[category] = dict(signed=signed, normalized=value, points=weight*value,
                               worlds=values, interval=base.intervals(samples),
                               weight=weight, domain=domain)
    domains = {}
    for domain in base.DOMAINS:
        keys = [k for k,r in stats.items() if r["domain"] == domain]
        total = sum(stats[k]["weight"] for k in keys)
        value = math.fsum(stats[k]["points"] for k in keys)/total
        samples = sum(stats[k]["weight"]*signed_draw[k].clip(0,1) for k in keys)/total
        domains[domain] = dict(normalized=value, per_1000=1000*value,
                               signed=math.fsum(stats[k]["signed"]*stats[k]["weight"]
                                                for k in keys)/total,
                               interval=base.intervals(samples))
    stack = np.stack(list(signed_draw.values())).clip(0,1)
    points = np.asarray([s["weight"] for s in stats.values()]) @ stack
    aggregate = base.totals({k:v["normalized"] for k,v in stats.items()})
    return dict(categories=stats, domains=domains, integrated=original,
                interval=base.intervals(np.minimum(points,200000*stack.min(0))), **aggregate)


def calculate(panel=None, d1=None, plan=None, proof=None):
    """Always returns null official fields. Inputs require independent verification."""
    reasons = coverage(panel)
    result = dict(version=VERSION, eligible=False, official=False, bns=None, candidate=None,
                  domains=None, categories=None, uncapped=None, cap=None, interval=None,
                  classes=dict.fromkeys(base.CLASS), blockers=reasons, nec=None,
                  sensitivity=sensitivity(), definition_sha256=base.digest(definition()))
    if not reasons:
        result.update(nec=summarize(panel), panel_sha256=base.digest(panel),
                      trace_sha256=panel["trace_sha256"], scope=panel["scope"])
        if panel["scope"] == "development":
            reasons.append("public development only")
    if plan is None or proof is None:
        reasons.append("missing D2 commitment or review")
    if d1 is None:
        reasons.append("missing D1 base")
    else:
        submission, precommit, review = d1
        baseline = base.calculate(*d1)
        reasons.extend(baseline["blockers"])
        result["d1_sha256"] = base.digest(baseline)
    if reasons:
        return result
    meta = submission["metadata"]
    base.must(base.canonical(panel["identity"]) ==
              base.canonical({k:meta[k] for k in ("model", "machine", "profile")}))
    base.must(panel["model_sha256"] == meta["model"]["model_sha256"])
    base.must(meta["machine"]["gpu"] is None)
    base.must(base.canonical(plan) == base.canonical(link(precommit,panel)))
    base.must(base.canonical(proof) == base.canonical(receipt(plan,panel,submission,review)))
    result.update(combine(baseline["categories"], result["nec"]["groups"]))
    result["classes"][meta["model"]["class"]] = result["candidate"]
    result.update(plan_sha256=base.digest(plan), proof_sha256=base.digest(proof))
    return result


def main():
    from .nec_bns_report import export
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    package = files("bioneuron_bench")
    source = sha256(package.joinpath("nec_adapter.py").read_bytes()).hexdigest()
    panel = run_panel(args.out, Adapter, Sham, source)
    export(calculate(panel), args.out)


if __name__ == "__main__":
    main()

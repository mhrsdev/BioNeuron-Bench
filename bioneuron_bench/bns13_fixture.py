"""Synthetic test records. A self-issued review is never a credential."""
import math
from .bns13 import reference,VERSION,PLAN,DOMAINS,digest,totals


def metadata():
    return dict(
        model=dict(name="Synthetic fixture",version="1",architecture="arithmetic only",**{"class":"general"},
                   git_commit="1"*40,model_sha256="2"*64,config_sha256="3"*64,neurons=1,
                   synapses=1,parameters=1,learning="simulated",gradient=False,external_memory=False,
                   external_classifier=False,pretraining="none"),
        machine=dict(cpu="synthetic",gpu=None,device_settings="fixture",precision="float64",os="fixture",
                     software="fixture"),
        profile=dict(track="synthetic controls",policy="not a participant",feedback="scripted",
                     budget=dict(bytes=2**26,seconds=100,joules=20),overclock_settings="six mandatory modes"),
        test_date="2026-01-01",benchmark=VERSION,measurements=dict(
            learning_curve=[.75,1.],forgetting_curve=[0.,0.],error_rate=0.,capacity_facts=10**6,
            latency_ms=dict(p50=1.,p95=1.,p99=1.),energy_j=10.,ram_peak_bytes=2**20,vram_peak_bytes=None,
            overclock=[dict(mode=m,accuracy=1.,wall_s=10.,bytes=2**20,joules=1.) for m in ("eco","normal","boost","turbo","extreme","adaptive")]),
        failed_experiments=[],unsupported=[],limitations=["Synthetic arithmetic. No execution evidence."],
        review_status="reviewed")


def fake_review(sub):
    """For conformance tests only. A participant must never create either record."""
    meta = sub["metadata"]
    fixed = digest(reference())
    plan = dict(reference_sha256=fixed,seed_commitment="4"*64,split_commitment="5"*64,
                policy_commitment="6"*64,**{k:meta[k] for k in ("model","machine","profile")})
    proof = dict(reference_sha256=fixed,precommit_sha256=digest(plan),metadata_sha256=digest(meta),
                 submission_sha256=digest(sub),reviewer="SELF-ISSUED SYNTHETIC FIXTURE",
                 verified={r["receipt"]:digest(r) for r in sub["rows"] if r["status"]=="tested"})
    return plan,proof


def fixture(chance=False):
    rows = []
    for spec in reference()["cells"]:
        c,t,n = spec["category"],spec["test"],spec["count"]
        raw = {k:spec[k] for k in ("count","tasks","facts","size","base_size") if k in spec}
        if c=="biological":
            if t=="events":
                raw.update(tp=0 if chance else 1,fp=0,fn=int(chance))
            else:
                raw.update(rmse_mv=(20 if t=="voltage" else 1) if chance else 0)
        else:
            correct = n//spec["classes"] if chance else n
            raw.update(correct=[correct//6]*6 if t=="waveform" else correct)
        if c=="speed":
            raw.update(dict(rate=1000) if t=="sustained" else dict(ms=1))
        if c=="resources":
            raw.update(bytes=1048576,operations=100000,mj=1)
        if c=="scalability":
            raw.update(bytes=1024,base_bytes=1024,rate=10,base_rate=10)
        rows.append(dict(category=c,test=t,level=spec["level"],replicate=spec["replicate"],
                         status="tested",raw=raw,receipt=digest(["synthetic",spec,raw])))
    submission = dict(metadata=metadata(),rows=rows)
    return submission,*fake_review(submission)


def sensitivity():
    """Profile math alone, never claim workload realizability."""
    profiles = {f"equal_{v}":dict.fromkeys(PLAN,v) for v in (0,.25,.5,.75,1)}
    profiles.update(weak_robustness=dict(profiles["equal_1"],robustness=.1),
                    zero_robustness=dict(profiles["equal_1"],robustness=0),
                    zero_knowledge=dict(profiles["equal_1"],knowledge=0))
    profiles["signed_null"] = dict.fromkeys(PLAN,max(0.,math.fsum([-.1,.1])/2))
    results = {}
    for key,x in profiles.items():
        summary = totals(x)
        domain = {}
        for d in DOMAINS:
            weights = {c:v[0] for c,v in PLAN.items() if v[1]==d}
            domain[d] = sum(weights[c]*x[c] for c in weights)/sum(weights.values())
        grouped = 200000*min(domain.values())
        prior = min(grouped,100000*math.prod(domain.values())**.2)
        results[key] = dict(**summary,grouped_candidate=min(summary["uncapped"],grouped),
                            earlier_envelope=prior,domains=domain)
    return results

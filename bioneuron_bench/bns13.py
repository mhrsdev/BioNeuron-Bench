"""BNS13-D1 research arithmetic. No public awards or authentication."""
from collections import Counter,defaultdict
from datetime import date
from functools import lru_cache
from hashlib import sha256
from importlib.resources import files
import json
import math
import re

import numpy as np
from jsonschema import Draft202012Validator

VERSION = "BNS13-D1"
CLASS = ("single_neuron","network","biophysical","general")
PLAN = {
    "online": (10000,"cognitive","cold online few_shot unlabeled"),
    "continual": (10000,"cognitive","immediate final"),
    "knowledge": (12000,"knowledge","acquisition direct delayed interference correction persistence"),
    "reasoning": (10000,"cognitive","rules composition causal"),
    "transfer": (8000,"cognitive","generalization transfer"),
    "multimodal": (8000,"cognitive","temporal spatial joint waveform"),
    "adaptability": (7000,"cognitive","reversal drift budget"),
    "biological": (10000,"biological","voltage events spines"),
    "robustness": (5000,"cognitive","noise fault"),
    "speed": (5000,"efficiency","ready update sustained"),
    "resources": (5000,"efficiency","inference learning"),
    "scalability": (5000,"scalability","width horizon"),
    "grand": (5000,"cognitive","integrated")
}
DOMAINS = tuple(dict.fromkeys(v[1] for v in PLAN.values()))
CELL = ("category","test","level","replicate")


def must(condition,message="invalid BNS13 record"):
    if not condition:
        raise ValueError(message)


def canonical(obj):
    return json.dumps(obj,allow_nan=False,separators=(",",":"),sort_keys=True).encode("ascii")


def digest(obj):
    return sha256(canonical(obj)).hexdigest()


def exact_keys(items):
    obj = dict(items)
    must(len(items)==len(obj),"duplicate JSON field")
    return obj


def loads(text):
    data = json.loads(text,object_pairs_hook=exact_keys)
    canonical(data)
    return data


def reference():
    rows = []
    for cat,(points,domain,names) in PLAN.items():
        for test in names.split():
            for level in range(1,13):
                k,n = 4,1000
                extra = {}
                if cat=="continual":
                    k = 8
                    extra["tasks"] = 10**(1+(level-1)//3)
                    n = k*extra["tasks"]
                if cat=="knowledge":
                    n = 10**(2+sum(level>t for t in (2,4,6,9)))
                    extra["facts"] = n
                if test=="joint":
                    k = 2
                if test=="waveform":
                    extra["prefixes_ms"] = [50,100,200,300,500,1000]
                    k,n = 8,6000
                if cat=="biological":
                    k,n = None,10000
                if cat=="scalability":
                    base = 32 if test=="width" else 100
                    extra.update(base_size=base,size=base*2**(1+(level-1)//2))
                for rep in range(5):
                    rows.append(dict(category=cat,test=test,level=level,replicate=rep,
                                     classes=k,count=n,**extra))
    return dict(version=VERSION,plan=PLAN.copy(),cells=rows)


@lru_cache
def validator(kind):
    must(kind in ("submission","precommit","review","result"))
    path = files("bioneuron_bench").joinpath("schemas").joinpath(f"bns13-{kind}.schema.json")
    schema = loads(path.read_bytes())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def validate(kind,data):
    # Never include submitted contents in the diagnostic.
    error = next(validator(kind).iter_errors(data),None)
    must(error is None,"invalid "+kind+" schema")
    canonical(data)


def positive(v):
    return type(v) in (int,float) and math.isfinite(v) and 0<v<=1e25


def integer(v):
    return type(v)==int and 0<=v<=10**15


def component(spec,raw):
    """Recompute one signed component from measured inputs under an external spec."""
    cat,test,n = spec["category"],spec["test"],spec["count"]
    must(type(raw)==dict)
    data = raw.copy()
    for field in ("count","tasks","facts","base_size","size"):
        if field in spec:
            value = data.pop(field,None)
            must(integer(value) and value==spec[field])
    if cat=="biological":
        if test=="events":
            must(set(data)=={"tp","fp","fn"} and all(integer(x) for x in data.values()))
            tp = data["tp"]
            must(tp+data["fn"]>0 and tp+max(data["fp"],data["fn"])<=n//2)
            return 2*tp/(sum(data.values())+tp)
        must(set(data)=={"rmse_mv"})
        err = data["rmse_mv"]
        must(type(err) in (int,float) and 0<=err<=1e25)
        return max(0.,1.-err/(1 if test=="spines" else 20))
    hits = data.pop("correct",None)
    if test=="waveform":
        must(type(hits)==list and len(hits)==6 and all(integer(x) and x<=1000 for x in hits))
        hits = sum(hits)
    must(integer(hits) and hits<=n)
    k = spec["classes"]
    q = (k*hits-n)/((k-1)*n)
    must(all(positive(v) for v in data.values()))
    d = 1.
    if cat=="speed":
        if test=="sustained":
            must(set(data)=={"rate"})
            d = data["rate"]/(1000+data["rate"])
        else:
            must(set(data)=={"ms"})
            d = 1/(1+data["ms"])
    elif cat=="resources":
        must(set(data)=={"bytes","operations","mj"})
        must(integer(data["bytes"]) and integer(data["operations"]))
        d = math.exp(-math.fsum(math.log1p(v) for v in
                               (data["bytes"]/1048576,data["operations"]/100000,data["mj"]))/3)
    elif cat=="scalability":
        must(set(data)=={"rate","base_rate","bytes","base_bytes"})
        must(integer(data["bytes"]) and integer(data["base_bytes"]))
        d = math.sqrt(min(1.,data["rate"]/data["base_rate"])*min(1.,data["base_bytes"]/data["bytes"]))
    else:
        must(not data)
    return q*d if q>0 else q


def totals(values):
    must(set(values)==set(PLAN) and all(type(v) in (int,float) and 0<=v<=1 for v in values.values()))
    points = {c:PLAN[c][0]*v for c,v in values.items()}
    additive = math.fsum(points.values())
    cap = 200000*min(values.values())
    return dict(uncapped=additive,cap=cap,candidate=min(additive,cap),
                limiting=[c for c,v in values.items() if v==min(values.values())],
                reason="weakest_category" if cap<additive else "allocation_sum")


def check_profile(meta):
    must(date.fromisoformat(meta["test_date"]).isoformat()==meta["test_date"])
    m,h,p = meta["model"],meta["machine"],meta["profile"]
    must(all(integer(m[k]) for k in ("neurons","synapses","parameters")))
    if m["class"]=="single_neuron":
        must(m["neurons"]==1)
    must(integer(p["budget"]["bytes"]) and all(positive(v) for v in p["budget"].values()))
    r = meta["measurements"]
    for key in ("capacity_facts","ram_peak_bytes","vram_peak_bytes"):
        must(r[key] is None or integer(r[key]))
    if r["latency_ms"] is not None:
        lat = r["latency_ms"]
        must(0<lat["p50"]<=lat["p95"]<=lat["p99"])
    must(len({b["mode"] for b in r["overclock"]})==len(r["overclock"]))
    blockers = [k for k,v in r.items() if v is None and (k!="vram_peak_bytes" or h["gpu"] is not None)]
    vram = r["vram_peak_bytes"]
    if h["gpu"] is None:
        must(vram in (None,0))
    elif vram is not None:
        must(vram>0)
    must((r["ram_peak_bytes"] or 0)+(vram or 0)<=p["budget"]["bytes"])
    if len(r["overclock"])!=6:
        blockers.append("overclock")
    if r["energy_j"] is not None:
        must(0<r["energy_j"]<=p["budget"]["joules"])
    if r["ram_peak_bytes"] is not None:
        must(0<r["ram_peak_bytes"]<=p["budget"]["bytes"])
    for mode in r["overclock"]:
        must(0<mode["wall_s"]<=p["budget"]["seconds"] and integer(mode["bytes"])
             and 0<mode["bytes"]<=p["budget"]["bytes"])
        if mode["joules"] is None:
            blockers.append("unmetered mode")
        else:
            must(0<mode["joules"]<=p["budget"]["joules"])
    if meta["review_status"]!="reviewed":
        blockers.append("review_status")
    if meta["unsupported"] or meta["failed_experiments"]:
        blockers.append("unresolved failures or unsupported")
    return blockers


def attest(submission,precommit,review,ref):
    meta = submission["metadata"]
    if precommit is None or review is None:
        return False
    validate("precommit",precommit)
    validate("review",review)
    must(digest(ref)==precommit["reference_sha256"]==review["reference_sha256"])
    for key in ("model","machine","profile"):
        must(canonical(precommit[key])==canonical(meta[key]))
    must(digest(precommit)==review["precommit_sha256"])
    must(digest(meta)==review["metadata_sha256"])
    must(digest(submission)==review["submission_sha256"])
    verified = {r["receipt"]:digest(r) for r in submission["rows"] if r["status"]=="tested"}
    must(verified==review["verified"])
    return True


def intervals(x):
    return np.percentile(x,[2.5,97.5]).tolist()


def calculate(submission,precommit=None,review=None):
    """Reject malformed submissions. Partial panels get no aggregate or official value."""
    validate("submission",submission)
    meta = submission["metadata"]
    reasons = check_profile(meta)
    ref = reference()
    trusted = attest(submission,precommit,review,ref)
    if not trusted:
        reasons.append("no external manifest")
    def key(row):
        must(type(row["level"])==int and type(row["replicate"])==int)
        return tuple(row[k] for k in CELL)

    expected = {key(item):item for item in ref["cells"]}
    seen,receipts,values = set(),set(),{}
    statuses = Counter()
    for r in submission["rows"]:
        index = key(r)
        must(index in expected and index not in seen)
        seen.add(index)
        statuses[r["status"]] += 1
        token = r["receipt"]
        if token is not None:
            must(token not in receipts and re.fullmatch("[0-9a-f]{64}",token))
            receipts.add(token)
        if r["status"]!="tested":
            must(r["raw"] is None)
            continue
        must(token is not None)
        values[index] = component(expected[index],r["raw"])
    missing = [list(k) for k in expected if k not in seen]
    if len(values)!=len(expected):
        reasons.append("incomplete evidence")
    rng = np.random.default_rng(271828)
    draw = rng.integers(0,5,(10000,5))
    categories,boot,by_domain = {},{},defaultdict(list)
    for cat,(points,domain,names) in PLAN.items():
        tests = {}
        grouped = []
        for test in names.split():
            rows = [[values.get((cat,test,l,i)) for i in range(5)] for l in range(1,13)]
            tests[test] = [None if None in r else math.fsum(r)/5 for r in rows]
            grouped.extend(rows)
        total = sum(x is not None for r in grouped for x in r)
        stats = dict(tested=total,required=len(grouped)*5,levels=tests,weight=points,domain=domain,
                     points=None,normalized=None,signed=None)
        if total==len(grouped)*5:
            worlds = [math.fsum(a)/len(grouped) for a in zip(*grouped)]
            v = math.fsum(worlds)/5
            signed = np.array(worlds)[draw].mean(axis=1)
            ci = intervals(signed)
            clipped = max(0.,min(1.,v))
            stats.update(signed=v,worlds=worlds,interval=ci,
                         chance_compatible=ci[0]<=0<=ci[1] if cat!="biological" else None,
                         normalized=clipped,points=points*clipped)
            boot[cat] = signed
        categories[cat] = stats
        by_domain[domain].append(cat)
    domains = {}
    for domain,cats in by_domain.items():
        denominator = sum(PLAN[c][0] for c in cats)
        complete = all(c in boot for c in cats)
        domains[domain] = None
        if complete:
            v = math.fsum(categories[c]["points"] for c in cats)/denominator
            normalized = sum(PLAN[c][0]*boot[c].clip(0,1) for c in cats)/denominator
            domains[domain] = dict(normalized=v,per_1000=1000*v,
                                   signed=math.fsum(PLAN[c][0]*categories[c]["signed"] for c in cats)/denominator,
                                   interval=intervals(normalized))
    scores = dict(uncapped=None,cap=None,candidate=None,interval=None,reason="blocked",limiting=[])
    classes = dict.fromkeys(CLASS)
    if not reasons:
        scores.update(totals({c:categories[c]["normalized"] for c in PLAN}))
        stack = np.stack([boot[c] for c in PLAN]).clip(0,1)
        base = np.asarray([v[0] for v in PLAN.values()]) @ stack
        scores["interval"] = intervals(np.minimum(base,200000*stack.min(0)))
        classes[meta["model"]["class"]] = dict(candidate=scores["candidate"],
                                                domains={d:v["per_1000"] for d,v in domains.items()})
    result = dict(version=VERSION,official=False,bns=None,eligible=False,
                  metadata=meta,reference_sha256=digest(ref),submission_sha256=digest(submission),
                  precommit_sha256=digest(precommit) if precommit is not None else None,
                  review_sha256=digest(review) if review is not None else None,blockers=reasons,
                  missing=missing,coverage=dict(statuses),classes=classes,domains=domains,
                  categories=categories,**scores)
    validate("result",result)
    return result

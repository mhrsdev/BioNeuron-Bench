"""X1a candidate evidence arithmetic. Provides no eligibility or authenticity."""
import math
import json
import numpy as np
import re
from statistics import fmean
from itertools import product


DOMAINS = {
    "cognitive": ("composition","memory","adaptation","grand","continual","audio","multimodal"),
    "biological": ("voltage","events"),
    "efficiency": ("prediction","learning"),
    "scalability": ("size","horizon"),
    "knowledge": ("acquisition","direct","delayed","reasoning","transfer","contradiction",
                  "correction","interference","persistence"),
}
COVERAGE = frozenset((domain,*ids) for domain,tests in DOMAINS.items()
                     for ids in product(tests,range(1,13),range(5)))
SCOPE = {"revision","model","hardware","precision","policy","track"}
FIELDS = {"domain","test","level","replicate","value","status","digest","scope","raw"}


def require(ok):
    if not ok:
        raise ValueError("invalid or incomplete X1a evidence")


def number(x):
    require(type(x) in (int,float) and math.isfinite(x) and abs(x)<=1e30)
    return x


def discount(q,d):
    require(-1<=number(q)<=1 and 0<=number(d)<=1)
    return q-max(q,0.)*(1.-d)


def component(domain,test,level,raw):
    require(domain in DOMAINS and test in DOMAINS[domain] and type(level)==int and 1<=level<=12)
    require(type(raw)==dict)
    for v in raw.values():
        require(number(v)>=0)
    if domain=="biological":
        if test=="voltage":
            require(set(raw)=={"rmse_mv"})
            return max(0.,1-raw["rmse_mv"]/20)
        require(set(raw)=={"tp","fn","fp"} and all(type(v)==int for v in raw.values()))
        require(raw["tp"]+raw["fn"]>0)
        return 2*raw["tp"]/(sum(raw.values())+raw["tp"])
    data = raw.copy()
    k = data.pop("classes",None)
    require(type(k)==int and 2<=k<=1_000_000)
    if test in ("composition","memory","adaptation","grand"):
        require(k==4)
    if test=="grand":
        require(set(data)=={"direct","recall"} and max(data.values())<=1)
        acc = fmean(data.values())
        data.clear()
    else:
        acc = number(data.pop("accuracy",None))
        require(acc<=1)
    q = (k*acc-1)/(k-1)
    if test=="continual":
        n = data.pop("tasks",None)
        require(type(n)==int and n==10**(1+(level-1)//3))
    if domain=="knowledge":
        n = data.pop("facts",None)
        require(type(n)==int and n==(100,100,1000,1000,10000,10000,100000,100000,
                                      100000,1000000,1000000,1000000)[level-1])
    if domain=="efficiency":
        anchors = {"ms":1,"bytes":1048576,"operations":100000,"mj":1}
        require(set(data)==set(anchors) and min(data.values())>0)
        require(type(data["bytes"])==type(data['operations'])==int)
        return discount(q,math.exp(-fmean(math.log1p(data[key]/scale) for key,scale in anchors.items())))
    if domain=="scalability":
        require(set(data)=={"base_rate","rate","base_bytes","bytes","base_size","size"})
        require(min(data.values())>0 and data["size"]>data["base_size"])
        require(all(type(data[k])==int for k in ("base_bytes","bytes","base_size","size")))
        return discount(q,math.sqrt(min(1.,data["rate"]/data["base_rate"])*
                                    min(1.,data["base_bytes"]/data["bytes"])))
    require(not data)
    return q


def score(values):
    require(set(values)==set(DOMAINS) and all(0<=number(x)<=1 for x in values.values()))
    if min(values.values())==0:
        return 0.
    return 100000*min(math.exp(fmean(math.log(x) for x in values.values())),2*min(values.values()))


def calculate(scope,rows,review):
    """Only call with an external review mapping from an independent evaluator."""
    result = dict(official=False,bns=None,candidate=None,domains=None,eligible=False)
    if rows is not None and type(rows)==list:
        tags = [r.get("status") for r in rows if type(r)==dict]
        result["coverage"] = dict(expected=len(COVERAGE),submitted=len(rows),
                                  tested=tags.count("tested"),failed=tags.count("failed"),
                                  unsupported=tags.count("unsupported"))
    if review is None or rows is None:
        return dict(**result,status="unsupported")
    try:
        require(type(scope)==dict and set(scope)==SCOPE and scope["revision"]=="X1a")
        require(all(type(v)==str and v.strip() for v in scope.values()))
        require(type(review)==dict and set(review)==COVERAGE and len(rows)==len(COVERAGE))
        require(all(type(k)==tuple and all(type(i)==int for i in k[2:]) for k in review))
        verified,classes = {},{}
        def canonical(r):
            return json.dumps(r,sort_keys=True,allow_nan=False,separators=(",",":"))
        used,hashes = set(),set()
        groups = {k:[] for k in DOMAINS}
        for row in rows:
            require(type(row)==dict and set(row)==FIELDS and row["scope"]==scope)
            domain,test,level,rep = key = tuple(row[k] for k in ("domain","test","level","replicate"))
            require(type(rep)==int and type(level)==int and key in COVERAGE and key not in used)
            require(row["status"]=="tested" and canonical(review[key])==canonical(row))
            digest = row["digest"]
            require(re.fullmatch("[0-9a-f]{64}",digest) and digest not in hashes)
            val = component(domain,test,level,row["raw"])
            require(abs(number(row["value"])-val)<=1e-12)
            if domain!="biological":
                k = row["raw"]["classes"]
                require(classes.setdefault((domain,test,level),k)==k)
            verified[key] = val
            used.add(key)
            hashes.add(digest)
            groups[domain].append(val)
        signed = {k:fmean(v) for k,v in groups.items()}
        values = {k:max(0.,min(1.,v)) for k,v in signed.items()}
        tests,worlds = {},{}
        for d,items in DOMAINS.items():
            tests[d] = {t:[fmean(verified[d,t,l,i] for i in range(5)) for l in range(1,13)]
                        for t in items}
            worlds[d] = [fmean(verified[d,t,l,i] for t in items for l in range(1,13))
                         for i in range(5)]
        # Resample the same world indices jointly across all five domains.
        draw = np.random.default_rng(271828).integers(0,5,(10000,5))
        boot = {d:np.asarray(x)[draw].mean(axis=1) for d,x in worlds.items()}
        dist = [score({d:max(0.,float(x[i])) for d,x in boot.items()}) for i in range(10000)]
        def bounds(x):
            return np.percentile(x,[2.5,97.5]).tolist()
        result.update(candidate=score(values),domains=values,signed=signed,status="arithmetic_only",
                      per_1000={d:1000*v for d,v in values.items()},test_levels=tests,
                      worlds=worlds,signed_intervals={d:bounds(x) for d,x in boot.items()},
                      candidate_interval=bounds(dist))
    except (ValueError,TypeError,OverflowError,KeyError):
        result.update(status="invalid")
    return result

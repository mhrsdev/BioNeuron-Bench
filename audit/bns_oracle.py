"""X1a arithmetic oracle. No benchmark imports or execution of submissions."""
from collections import defaultdict
from itertools import product
import json
import math
import re
from statistics import fmean

DOMAINS = {
    "cognitive":"composition memory adaptation grand continual audio multimodal",
    "biological":"voltage events",
    "efficiency":"prediction learning",
    "scalability":"size horizon",
    "knowledge":"acquisition direct delayed reasoning transfer contradiction correction interference persistence",
}
GRID = {(d,t,l,i) for d,axis in DOMAINS.items()
        for t,l,i in product(axis.split(),range(1,13),range(5))}


def need(valid):
    if not valid:
        raise ValueError("invalid or incomplete evidence")


def number(x):
    need(type(x) in (float,int) and math.isfinite(x))
    return x


def combine(values):
    need(set(values)==set(DOMAINS) and all(0<=number(v)<=1 for v in values.values()))
    x = list(values.values())
    return 0. if 0 in x else 100000*min(2*min(x),math.exp(fmean(map(math.log,x))))


def discount(q,d):
    need(-1<=number(q)<=1 and 0<=number(d)<=1)
    return q*d if q>=0 else q


def component(domain,test,level,m):
    need(type(m) is dict and all(number(x)>=0 for x in m.values()))
    if domain=="biological":
        if test=="voltage":
            need(set(m)=={"rmse_mv"})
            return max(0.,20-m["rmse_mv"])/20
        need(set(m)=={"tp","fp","fn"} and all(type(n) is int for n in m.values()))
        need(m["tp"]+m["fn"]>0)
        return 2*m["tp"]/(sum(m.values())+m["tp"])
    c = m.get("classes")
    need(type(c) is int and 2<=c<=1000000)
    if test in ("composition","memory","adaptation","grand"):
        need(c==4)
    expected = {"accuracy","classes"}
    if test=="grand":
        expected = {"direct","recall","classes"}
        need(max(m["direct"],m["recall"])<=1)
        p = (m["direct"]+m["recall"])/2
    else:
        p = m["accuracy"]
        need(p<=1)
    q = (p-1/c)/(1-1/c)
    d = 1.
    if test=="continual":
        expected.add("tasks")
        need(type(m["tasks"]) is int and m["tasks"]==10**(1+(level-1)//3))
    if domain=="knowledge":
        expected.add("facts")
        need(type(m["facts"]) is int and m["facts"]==10**(2+sum(level>k for k in (2,4,6,9))))
    if domain=="efficiency":
        units = dict(ms=1,mj=1,operations=100000,bytes=2**20)
        expected.update(units)
        need(all(m[k]>0 for k in units) and type(m["bytes"]) is int and type(m["operations"]) is int)
        d = math.exp(-fmean(math.log1p(m[k]/v) for k,v in units.items()))
    if domain=="scalability":
        keys = "rate base_rate base_bytes bytes size base_size".split()
        expected.update(keys)
        need(all(m[k]>0 for k in keys) and m["size"]>m["base_size"])
        need(all(type(m[k]) is int for k in keys[2:]))
        d = min(1,math.sqrt(m["rate"]/m["base_rate"]))*min(1,math.sqrt(m["base_bytes"]/m["bytes"]))
    need(set(m)==expected)
    return discount(q,d)


def canonical(x):
    return json.dumps(x,allow_nan=False,sort_keys=True,separators=(",",":"))


def oracle(scope,rows,review):
    need(set(scope)==set("revision policy hardware precision model track".split()))
    need(scope["revision"]=="X1a" and all(type(v) is str and v.strip() for v in scope.values()))
    need(all(type(x) is tuple and all(type(n) is int for n in x[2:]) for x in review))
    need(set(review)==GRID and len(rows)==len(GRID))
    pool = defaultdict(list)
    classes = {}
    keys,digests = set(),set()
    for r in rows:
        need(set(r)==set("scope domain test level replicate digest status value raw".split()))
        key = (r["domain"],r["test"],r["level"],r["replicate"])
        need(all(type(i) is int for i in key[2:]) and key in GRID and key not in keys)
        need(canonical(review[key])==canonical(r) and scope==r["scope"])
        need(r["status"]=="tested" and re.fullmatch("[a-f0-9]{64}",r["digest"]))
        need(r["digest"] not in digests)
        keys.add(key)
        digests.add(r["digest"])
        val = component(*key[:3],r["raw"])
        if key[0]!="biological":
            k = r["raw"]["classes"]
            need(classes.setdefault(key[:3],k)==k)
        need(abs(number(r["value"])-val)<=1e-12)
        pool[r["domain"]].append(val)
    scores = {k:max(0.,min(1.,fmean(v))) for k,v in pool.items()}
    return scores,combine(scores)

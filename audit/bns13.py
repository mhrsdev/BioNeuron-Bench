"""Independent arithmetic and export checks for complete synthetic BNS13-D1 panels."""
import hashlib
import json
from math import fsum,prod
from pathlib import Path
import re
import numpy as np

CATEGORIES = "online continual knowledge reasoning transfer multimodal adaptability biological robustness speed resources scalability grand".split()
WEIGHTS = np.array([10000,10000,12000,10000,8000,8000,7000,10000,5000,5000,5000,5000,5000])
ITEMS = ["cold online few_shot unlabeled","immediate final",
         "acquisition direct delayed interference correction persistence",
         "rules composition causal","generalization transfer","temporal spatial joint waveform",
         "reversal drift budget","voltage events spines","noise fault","ready update sustained",
         "inference learning","width horizon","integrated"]
GROUPS = dict(cognitive=[0,1,3,4,5,6,8,12],knowledge=[2],biological=[7],
              efficiency=[9,10],scalability=[11])
PANEL = {(c,t,l,r) for c,items in zip(CATEGORIES,ITEMS) for t in items.split()
         for l in range(1,13) for r in range(5)}


def require(ok):
    if not ok:
        raise ValueError("audit mismatch")


def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(",",":"),
                                     allow_nan=False).encode()).hexdigest()


def metric(c,t,l,data):
    raw = data.copy()
    n = 1000
    k = 4
    if c=="continual":
        k = 8
        tasks = 10**((l+2)//3)
        n = tasks*k
        require(raw.pop("tasks")==tasks)
    if c=="knowledge":
        n = [100,100,1000,1000,10000,10000,100000,100000,100000,1000000,1000000,1000000][l-1]
        require(raw.pop("facts")==n)
    if c=="biological":
        require(raw.pop("count")==10000)
        if t=="events":
            require(set(raw)=={"tp","fp","fn"})
            require(all(type(x) is int and x>=0 for x in raw.values()))
            p = raw["tp"]
            require(p+raw["fn"]>0 and p+max(raw["fp"],raw["fn"])<=5000)
            return 2*p/(sum(raw.values())+p)
        require(set(raw)=={"rmse_mv"} and 0<=raw["rmse_mv"]<=1e25)
        return max(0,1-raw["rmse_mv"]/(20 if t=="voltage" else 1))
    if t=="joint":
        k = 2
    if t=="waveform":
        n,k = 6000,8
    require(raw.pop("count")==n)
    hits = raw.pop("correct")
    if t=="waveform":
        require(len(hits)==6 and all(type(x) is int and 0<=x<=1000 for x in hits))
        hits = sum(hits)
    require(type(hits) is int and 0<=hits<=n)
    score = (hits/n-1/k)/(1-1/k)
    require(all(type(x) in (float,int) and 0<x<=1e25 for x in raw.values()))
    d = 1
    if c=="speed":
        d = 1/(1+1000/raw.pop("rate")) if t=="sustained" else 1/(1+raw.pop("ms"))
    if c=="resources":
        d = prod((1+raw.pop("mj"),1+raw.pop("bytes")/1048576,1+raw.pop("operations")/1e5))**(-1/3)
    if c=="scalability":
        base = 32 if t=="width" else 100
        require(raw.pop("base_size")==base and raw.pop("size")==base*2**((l+1)//2))
        d = (min(1,raw.pop("rate")/raw.pop("base_rate"))*
             min(1,raw.pop("base_bytes")/raw.pop("bytes")))**.5
    require(not raw)
    return min(score,d*score)


def close(x,y):
    require(np.allclose(x,y,atol=1e-9,rtol=1e-12))


def verify(submission,precommit,review,result):
    """Arithmetic check for complete synthetic panels. Witness signatures remain external."""
    require(len(PANEL)==2220 and int(WEIGHTS.sum())==100000)
    require(result["official"] is False and result["eligible"] is False and result["bns"] is None)
    require(not result["blockers"] and not result["missing"])
    meta = submission["metadata"]
    for name,record in (("precommit",precommit),("submission",submission),("review",review)):
        require(digest(record)==result[name+"_sha256"])
    require(review["metadata_sha256"]==digest(meta) and result["metadata"]==meta)
    require(review["reference_sha256"]==precommit["reference_sha256"]==result["reference_sha256"])
    require(review["submission_sha256"]==digest(submission) and review["precommit_sha256"]==digest(precommit))
    for name in ("model","machine","profile"):
        require(digest(meta[name])==digest(precommit[name]))
    vals,receipts={},{}
    for row in submission["rows"]:
        key = tuple(row[k] for k in ("category","test","level","replicate"))
        require(key in PANEL and key not in vals and row["status"]=="tested")
        require(all(type(v) is int for v in key[2:]))
        h = row["receipt"]
        require(h not in receipts and re.fullmatch("[0-9a-f]{64}",h))
        receipts[h] = digest(row)
        vals[key] = metric(*key[:3],row["raw"])
    require(set(vals)==PANEL and receipts==review["verified"])
    require(set(result["categories"])==set(CATEGORIES))
    means = []
    for i,c in enumerate(CATEGORIES):
        stat = result["categories"][c]
        per = []
        for t in ITEMS[i].split():
            grid = [[vals[c,t,l,w] for w in range(5)] for l in range(1,13)]
            per.extend(grid)
            close(stat["levels"][t],np.mean(grid,axis=1))
        worlds = np.mean(per,axis=0)
        means.append(worlds)
        require(stat["tested"]==stat["required"]==len(per)*5 and stat["weight"]==WEIGHTS[i])
        close(worlds,stat["worlds"])
        close(worlds.mean(),stat["signed"])
        close(WEIGHTS[i]*max(0,worlds.mean()),stat["points"])
    a = np.array(means)
    profile = a.mean(axis=1).clip(0,1)
    draw = np.random.default_rng(271828).integers(0,5,(10000,5))
    hist = np.stack([(draw==w).sum(1) for w in range(5)])
    raw = a@hist/5
    boot = np.maximum(0.,np.minimum(raw,1.))
    for i,c in enumerate(CATEGORIES):
        close(result["categories"][c]["interval"],np.quantile(raw[i],[.025,.975]))
        close(result["categories"][c]["normalized"],profile[i])
    for group,indices in GROUPS.items():
        h = WEIGHTS[indices]/sum(WEIGHTS[indices])
        v = h@profile[indices]
        values = result["domains"][group]
        close(v,values["normalized"])
        close(v*1000,values["per_1000"])
        close(h@a[indices].mean(axis=1),values["signed"])
        close(np.quantile(h@boot[indices],[.025,.975]),values["interval"])
    scores = np.minimum(boot.min(0)*200000,WEIGHTS@boot)
    uncapped = fsum(WEIGHTS*profile)
    cap = profile.min()*200000
    close(result["uncapped"],uncapped)
    close(result["cap"],cap)
    close(result["candidate"],min(uncapped,cap))
    close(result["interval"],np.quantile(scores,[.025,.975]))
    for category,record in result["classes"].items():
        if category==meta["model"]["class"]:
            close(result["candidate"],record["candidate"])
        else:
            require(record is None)
    return float(min(uncapped,cap))

def verify_bundle(folder):
    import csv
    import html
    import io
    def read(name):
        f = folder/name
        require(not f.is_symlink() and f.is_file() and f.stat().st_size<16*1024*1024)
        return f.read_bytes().decode("utf8")
    def parse(s):
        def strict(pairs):
            obj = dict(pairs)
            require(len(obj)==len(pairs))
            return obj
        return json.loads(s,object_pairs_hook=strict)
    sub,plan,proof,result = (parse(read(n+".json")) for n in
                            ["submission","precommit","review","result"])
    require(plan["reference_sha256"]=="4ca953ec91accd825fe265103a61b7efd4a48eeeed7f593230f35f77cc2de427")
    score = verify(sub,plan,proof,result)
    csvdata = csv.reader(io.StringIO(read("result.csv")))
    require(next(csvdata)==["section","entry","value_json"])
    expected = {("evidence",str(i)):digest(v) for i,v in enumerate(sub["rows"])}
    for k,v in result.items():
        for tag,x in (v.items() if type(v) is dict else [("all",v)]):
            expected[k,tag] = digest({"value":x})
    for section,key,value in csvdata:
        require(expected.pop((section,key),None)==digest(parse(value)))
    require(not expected)
    page = read("index.html")
    markdown = read("result.md")
    blocks = re.findall(r"<pre>(.*?)</pre>",page,re.S)
    require(len(blocks)==2 and digest(parse(html.unescape(blocks[-1])))==digest(result))
    md = markdown.split("## Metadata, coverage, levels and intervals")
    require(len(md)==2 and digest(parse(md[-1]))==digest(result))
    for body in (html.unescape(blocks[0]),md[0]):
        require("Official score unavailable" in body and f"candidate {score:.4f}" in body)
    return score


if __name__=="__main__":
    import sys
    print(verify_bundle(Path(sys.argv[1])))

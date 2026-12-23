"""Validate arithmetic exports against an independently supplied review."""
import csv
import json
import math
from pathlib import Path
from statistics import fmean

import numpy as np
from audit.bns_oracle import DOMAINS, GRID, component, combine, need, oracle


def distinct(items):
    result = dict(items)
    need(len(items)==len(result))
    return result


def close(a,b):
    need(type(a) in (float,int) and math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-9))


def verify(folder,scope,rows,review):
    """Review inputs come from a separate evidence source, never the export."""
    root = Path(folder)
    need(not root.is_symlink() and root.is_dir())
    need({p.name for p in root.iterdir()}=={"arithmetic.json","levels.csv","README.md","index.html"})
    for p in root.iterdir():
        need(not p.is_symlink() and p.is_file() and p.stat().st_size<2**20)
    doc = json.loads((root/"arithmetic.json").read_bytes(),object_pairs_hook=distinct)
    need(doc["official"] is False and doc["eligible"] is False and doc["bns"] is None)
    domains,expected = oracle(scope,rows,review)
    need(doc["status"]=="arithmetic_only")
    close(doc["candidate"],expected)
    need(doc["coverage"]==dict(expected=len(GRID),submitted=len(GRID),tested=len(GRID),failed=0,unsupported=0))
    world_values = {}
    lines = {}
    for d,tests in DOMAINS.items():
        close(doc["domains"][d],domains[d])
        close(doc["per_1000"][d],1000*domains[d])
        blocks = []
        for test in tests.split():
            for level in range(1,13):
                raw = [component(d,test,level,review[d,test,level,i]["raw"]) for i in range(5)]
                blocks.append(raw)
                key = d,test,level
                lines[key] = fmean(raw)
                close(doc["test_levels"][d][test][level-1],lines[key])
        world_values[d] = np.array(blocks).mean(0)
        close(doc["signed"][d],float(world_values[d].mean()))
        need(np.allclose(world_values[d],doc["worlds"][d],atol=1e-12,rtol=0))
    ids = np.random.default_rng(271828).integers(0,5,(10000,5))
    counts = np.stack([(ids==i).sum(1) for i in range(5)],axis=1)
    mix = counts@np.stack(list(world_values.values())).T/5
    for i,d in enumerate(DOMAINS):
        need(np.allclose(doc["signed_intervals"][d],np.percentile(mix[:,i],[2.5,97.5]),
                         atol=1e-12,rtol=0))
    vals = np.clip(mix,0,1)
    candidates = [combine(dict(zip(DOMAINS,row.tolist()))) for row in vals]
    lo,hi = np.percentile(candidates,[2.5,97.5])
    close(doc["candidate_interval"][0],lo)
    close(doc["candidate_interval"][1],hi)
    with (root/"levels.csv").open(encoding="utf8",newline="") as f:
        for r in csv.DictReader(f):
            need(r["status"]=="arithmetic_only" and r["official"]=="False")
            close(float(r["signed"]),lines.pop((r["domain"],r["test"],int(r["level"]))))
            close(float(r["domain_per_1000"]),domains[r["domain"]]*1000)
            close(float(r["candidate"]),expected)
    need(not lines)
    report = (root/"README.md").read_text("utf8")
    want = ["X1a arithmetic only. No official score. Status arithmetic_only","",
            f"Candidate BNS {expected:.6f} / 100000",f"Descriptive paired interval {lo:.6f} to {hi:.6f}"]
    want.extend(f"{d} {1000*domains[d]:.6f} / 1000" for d in DOMAINS)
    need(report=="\n\n".join(want)+"\n")
    html = (root/"index.html").read_text("utf8")
    need(html=='<!doctype html><meta charset="utf-8"><title>X1a</title><pre>'+report+'</pre>')
    return expected

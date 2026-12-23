"""Development gate for witnessed, closed panels. Official judging is disabled."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import numpy as np

from .integrity import encode, valid, verify

MIN_WORLDS = 20
REQUIRED = {"model","baseline","no_learning","shuffled_feedback"}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def fingerprint(x):
    return sha256(encode(x)).hexdigest()


def interval(scores):
    """Paired resampling over independent world indices, never individual frames."""
    a = np.asarray(scores, dtype=float)
    check(a.ndim==1 and len(a)>=MIN_WORLDS and np.isfinite(a).all(), "invalid panel")
    rng = np.random.default_rng(271828)
    samples = np.concatenate([rng.choice(a,(100,len(a))).mean(1) for _ in range(100)])
    lo,hi = np.quantile(samples,[.025,.975])
    return [float(a.mean()),float(lo),float(hi)]


def audit(panel,witness):
    """Never use live secrets. Supply an independently published, closed witness."""
    check(type(panel) is dict and set(panel)=={"manifest","plan","openings","records","results"},
          "bad panel")
    check(type(witness) is dict and set(witness)=={"frozen","commitments","tip"},
          "independent witness required")
    manifest,plan = panel["manifest"],panel["plan"]
    check(type(plan) is dict and set(plan)=={"worlds","axes","revision","contract"} and
          plan["revision"]=="RC1-preflight" and valid(plan["contract"]), "bad plan")
    n = plan["worlds"]
    check(type(n) is int and MIN_WORLDS<=n<=10000, "need 20 to 10000 independent worlds per level")
    check(type(manifest) is dict and manifest.get("protocol")==fingerprint(plan),
          "plan must be committed before draw")
    check(type(plan["axes"]) is list and 1<=len(plan["axes"])<=64, "axes required")
    axes = {}
    count = 0
    for cfg in plan["axes"]:
        check(type(cfg) is dict and set(cfg)=={"name","levels","classes","permutation","count"},
              "bad axis contract")
        key = cfg["name"]
        check(type(key) is str and re.fullmatch("[a-z][a-z0-9_]{0,47}",key) and key not in axes,
              "non-unique axis")
        check(all(type(cfg[k]) is int for k in ["levels","count","classes"]) and
              1<=cfg["levels"]<=64 and 2<=cfg["classes"]<=1024 and
              1<=cfg["count"]<=10**9 and cfg["count"]%cfg["classes"]==0 and
              cfg["permutation"] in ["shuffle","preserve"],"invalid level or panel")
        axes[key] = cfg
        count += n*cfg["levels"]
    check(count<=100000 and type(panel["results"]) is list and
          len(panel["results"])==len(manifest["cases"])==count, "incomplete registered plan")
    expected = [(k,l,i) for k,cfg in axes.items() for l in range(1,cfg["levels"]+1)
                for i in range(n)]
    check(manifest["cases"]==[fingerprint(v) for v in expected], "case order mismatch")
    check(type(panel["openings"]) is list and len(panel["openings"])==count,"missing draws")
    reveals = []
    for pair in panel["openings"]:
        check(type(pair) is list and len(pair)==2 and all(valid(v) for v in pair),"invalid draw")
        reveals.append(tuple(bytes.fromhex(v) for v in pair))
    receipt = verify(manifest,reveals,panel["records"],**witness)
    check(not receipt["incomplete"], "failed or incomplete run")
    per_level = defaultdict(lambda:defaultdict(list))
    streams = set()
    for (key,l,i),r,rec in zip(expected,panel["results"],panel["records"]):
        check(type(r) is dict and set(r)=={"stream","hits","permutation","balance"} and
              fingerprint(r)==rec["prediction"], "result receipt mismatch")
        cfg = axes[key]
        k,m = cfg["classes"],cfg["count"]
        check(valid(r["stream"]) and r["stream"] not in streams, "duplicate stream")
        streams.add(r["stream"])
        check(type(r["balance"]) is list and all(type(x) is int for x in r["balance"])
              and r["balance"]==[m//k]*k, "unbalanced panel")
        shuffled = cfg["permutation"]=="shuffle"
        check((valid(r["permutation"]) if shuffled else r["permutation"] is None),
              "permutation evidence mismatch")
        arms = REQUIRED|({"permuted"} if shuffled else set())
        hits = r["hits"]
        check(type(hits) is dict and set(hits)==arms and
              all(type(x) is int and 0<=x<=m for x in hits.values()), "invalid arms")
        for arm in sorted(arms):
            per_level[key,l][arm].append((hits[arm]*k-m)/(m*(k-1)))
    summary = []
    for (axis,level),rows in per_level.items():
        delta = np.subtract(rows["model"],rows["baseline"])
        summary.append(dict(axis=axis,level=level,signed={k:interval(v) for k,v in rows.items()},
                            paired_minus_baseline=interval(delta)))
    return dict(complete=True,official=False,bns=None,worlds=n,summary=summary,
                status="Closed development evidence only. External adjudication required.")


def read(path):
    def unique(items):
        obj = dict(items)
        check(len(obj)==len(items), "duplicate field")
        return obj
    check(path.is_file() and not path.is_symlink() and path.stat().st_size<=64*2**20,
          "expected a regular file of at most 64 MiB")
    return json.loads(path.read_bytes(),object_pairs_hook=unique)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel",type=Path)
    parser.add_argument("--witness",type=Path,required=True,help="independent closed draw record")
    parser.add_argument("--official",action="store_true",help="always rejected in the RC")
    args = parser.parse_args()
    if args.official:
        parser.error("Official certification is unavailable.")
    try:
        check(not args.panel.samefile(args.witness),"separate witness file required")
        print(json.dumps(audit(read(args.panel),read(args.witness)),allow_nan=False))
    except (KeyError,TypeError,ValueError,OSError,OverflowError,RecursionError):
        parser.error("Invalid or incomplete evidence. Check the RC admission contract.")


if __name__=="__main__":
    main()

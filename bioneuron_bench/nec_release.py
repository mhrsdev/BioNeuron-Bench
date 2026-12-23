"""RG1 offline draft validator. Verified evidence never implies permission to release."""
import argparse
import hashlib
import math
from importlib.resources import files
import os
from pathlib import Path
import re
import stat
import sys
import tempfile

from . import nec_disclosure as memory
from .bns13 import canonical, digest, loads, must


VERSION = "RG1-draft"
PRE = ("base_plan.json","d2_plan.json","memory_plan.json","declaration.json")
POST = ("submission.json","base_review.json","panel.json","d2_review.json",
        "memory_review.json","trace.jsonl.gz")
NAMES = PRE + POST + ("commit.json","closure.json")
BLOCKS = ["unmetered NEC energy","separate independent judge required",
          "full adjudicated coverage unavailable","scoring policy unratified"]


def implementation():
    package = files("bioneuron_bench")
    paths = ["nec_release.py","nec_disclosure.py","nec_bns.py","nec_bns_panel.py",
             "nec_adapter.py","nec.py","nec_world.py","bns13.py","engine.py"]
    paths += ["schemas/bns13-"+name+".schema.json"
              for name in ("submission","result","review","precommit")]
    return digest({k:sha(package.joinpath(k).read_bytes()) for k in paths})


def sha(data):
    return hashlib.sha256(data).hexdigest()


def token(value, size=64):
    must(type(value) is str and re.fullmatch("[a-f0-9]{%d}" % size,value))


def regular(path, limit):
    info = path.lstat()
    must(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and 0 < info.st_size <= limit)
    with path.open("rb") as handle:
        must(os.path.samestat(info,os.fstat(handle.fileno())))
        value = handle.read(limit+1)
    must(len(value) == info.st_size)
    return value


def safe_path(path):
    absolute = Path(os.path.abspath(path))
    for item in (absolute,*absolute.parents):
        info = item.lstat()
        must(not stat.S_ISLNK(info.st_mode) and
             not getattr(info,"st_file_attributes",0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    return absolute


def snapshot(folder, trust, pin):
    token(pin)
    folder, trust = safe_path(folder), safe_path(trust)
    must(folder.is_dir() and folder not in trust.parents)
    raw = regular(trust,16384)
    must(sha(raw) == pin)
    must({p.name for p in folder.iterdir()} == set(NAMES))
    blobs = {}
    for k in NAMES:
        limit = {"trace.jsonl.gz":64,"submission.json":8,"panel.json":4}.get(k,1)
        blobs[k] = regular(safe_path(folder/k),limit*2**20)
    return loads(raw),blobs


def signatures():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    return Ed25519PublicKey


def message(claim):
    return b"BioNeuron-Bench/RG1/offline/v1\0" + canonical(claim)


def verify_envelope(envelope, key, expected):
    must(type(envelope) is dict and set(envelope)=={"claim","signature"})
    must(canonical(envelope["claim"]) == canonical(expected))
    token(envelope["signature"],128)
    signatures().from_public_bytes(bytes.fromhex(key)).verify(
        bytes.fromhex(envelope["signature"]),message(expected))


def binding(trust):
    must(type(trust) is dict and set(trust)=={"version","run","scope","implementation",
         "freeze","registrar","reviewer","commit_sha256"})
    must(trust["version"]==VERSION and trust["scope"] in ("review","fixture"))
    must(trust["implementation"]==implementation())
    token(trust["run"])
    token(trust["commit_sha256"])
    must(type(trust["freeze"]) is int and 0 < trust["freeze"] <= 10**11)
    a,b = trust["registrar"], trust["reviewer"]
    for role in (a,b):
        must(type(role) is dict and set(role)=={"id","key"})
        must(type(role["id"]) is str and re.fullmatch("[a-z][a-z0-9_-]{2,63}",role["id"]))
        token(role["key"])
    must(a["id"]!=b["id"] and a["key"]!=b["key"])
    return {k:trust[k] for k in ("version","scope","run","implementation","freeze")}


def claims(trust, blobs, times, costs):
    common = binding(trust)
    pre = dict(common, event="commit", authority=trust["registrar"],
               reviewer=trust["reviewer"], inputs={k:sha(blobs[k]) for k in PRE})
    end = dict(common, event="review", authority=trust["reviewer"],
               previous=trust["commit_sha256"], inputs={k:sha(blobs[k]) for k in POST},
               times=times, resources=costs)
    return pre,end


def authenticate(trust, blobs):
    must(set(blobs)==set(NAMES) and sha(blobs["commit.json"])==trust["commit_sha256"])
    commit = loads(blobs["commit.json"])
    closure = loads(blobs["closure.json"])
    times = closure["claim"]["times"]
    costs = closure["claim"]["resources"]
    pre,end = claims(trust,blobs,times,costs)
    verify_envelope(commit,trust["registrar"]["key"],pre)
    verify_envelope(closure,trust["reviewer"]["key"],end)
    must(type(times) is dict and set(times)=={"start","finish","review"})
    must(all(type(v) is int for v in times.values()))
    must(trust["freeze"]<times["start"]<times["finish"]<times["review"]<=10**11)
    return times,costs


def resources(panel,d,budget):
    rows = [s for w in panel["worlds"] for a in w["arms"] for s in a["stages"]]
    size = memory.inventory(d)
    peak = max(row["rss"] for row in rows)
    must(size["total_bytes"] is not None and
         size["buffers"]<=peak<=budget["bytes"] and size["total_bytes"]<=budget["bytes"])
    elapsed = panel["seconds"]
    must(0<elapsed<=budget["seconds"])
    return dict(ticks=sum(r["ticks"] for r in rows),
                operations=sum(r["ops"] for r in rows),seconds=elapsed,
                managed_ms=math.fsum(r["wall_ms"] for r in rows), rss_peak=peak,
                state=size, energy_j=panel["machine"]["joules"],
                hardware_id=d["hardware_id"], timing=d["timing"],
                machine=digest(panel["machine"]), identity=digest(panel["identity"]),
                budget=budget)


def crosscheck(trust,times,costs,panel,d,submission,review):
    must(trust["scope"]==panel["scope"] and review["reviewer"]==trust["reviewer"]["id"])
    must(d["custody"]=="judge_retained")
    token(d["hardware_id"])
    must(d["timing"] in ("exclusive","shared"))
    meta = submission["metadata"]
    must(canonical(panel["identity"])==canonical({k:meta[k] for k in ("model","machine","profile")}))
    must(canonical(d["identity"])==canonical(panel["identity"]))
    derived = resources(panel,d,meta["profile"]["budget"])
    must(canonical(derived)==canonical(costs))
    must(derived["managed_ms"]<=1000*derived["seconds"]<=1000*(times["finish"]-times["start"]))
    must(meta["measurements"]["ram_peak_bytes"]>=derived["state"]["buffers"])
    return derived


def gate(trust,blobs):
    times,costs = authenticate(trust,blobs)
    data = {k[:-5]:loads(v) for k,v in blobs.items() if k.endswith(".json")}
    panel, d = data["panel"],data["declaration"]
    base = data["submission"],data["base_plan"],data["base_review"]
    result = crosscheck(trust,times,costs,panel,d,base[0],base[2])
    with tempfile.TemporaryDirectory(prefix="rg1-") as stage:
        trace = Path(stage)/"trace.jsonl.gz"
        trace.write_bytes(blobs["trace.jsonl.gz"])
        verified = memory.assess(panel,trace,d,data["memory_plan"],data["memory_review"],
                                 base,data["d2_plan"],data["d2_review"])
    expected = ["unmetered NEC energy"]
    if panel["scope"]=="fixture":
        expected.append("non-review scope")
    must(verified["blockers"]==expected and verified["comparison"]=="within_panel_descriptive")
    must(verified["trace"]["ticks"]==result["ticks"])
    return dict(version=VERSION,status="receipts_verified_release_blocked",
                eligible=False,official=False,candidate=None,bns=None,
                blockers=BLOCKS+expected[1:],scope=panel["scope"],
                resources=result,implementation=trust["implementation"],
                run=trust["run"],commit_sha256=trust["commit_sha256"],
                review_sha256=sha(blobs["closure.json"]),trace_sha256=sha(blobs["trace.jsonl.gz"]))


def execute(folder,trust,pin):
    stage = "dependency"
    try:
        signatures()
        stage = "inventory_or_pin"
        source,blobs = snapshot(folder,trust,pin)
        stage = "provenance_or_evidence"
        result = gate(source,blobs)
        result["trust_sha256"] = pin
        return 3,result
    except Exception:
        # Do not echo paths, credentials, parser diagnostics or untrusted text.
        return 2,dict(version=VERSION,status="rejected",eligible=False,official=False,
                      candidate=None,bns=None,blockers=[stage])


def export(out,result):
    out.mkdir(exist_ok=False,parents=True)
    lines = ["# RG1 receipt validation", "", "No official score. Release blocked.", "",
             "Status = "+result["status"], ""]
    lines.extend("* "+k for k in result["blockers"])
    if "resources" in result:
        r = result["resources"]
        lines.extend(["", "Scope = "+result["scope"], "Run = "+result["run"],
                      "Ticks = "+str(r["ticks"]), "Operations = "+str(r["operations"]),
                      "Accounted state bytes = "+str(r["state"]["total_bytes"]),
                      "Sampled process peak bytes = "+str(r["rss_peak"]),
                      "NEC energy unavailable. No claim of operator independence."])
    (out/"report.json").write_bytes(canonical(result)+b"\n")
    (out/"report.md").write_text("\n".join(lines)+"\n",encoding="utf8",newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle",required=True,type=Path)
    parser.add_argument("--trust",required=True,type=Path)
    parser.add_argument("--pin",required=True)
    parser.add_argument("--out",required=True,type=Path)
    args = parser.parse_args()
    code,result = execute(args.bundle,args.trust,args.pin)
    try:
        export(args.out,result)
    except OSError:
        print("Cannot create fresh validation report",file=sys.stderr)
        return 2
    print(result["status"])
    return code


if __name__=="__main__":
    sys.exit(main())

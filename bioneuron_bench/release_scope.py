"""SC1. Fail-closed coverage ledger for the named public development revision."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from html import escape
from importlib.resources import files
from io import StringIO
from pathlib import Path

from . import bns13 as base
from .bns13 import canonical, digest, loads, must
from .nec_release import regular, safe_path


LOCK = "release-scope.json"
LIMIT = 16*2**20
ARTIFACTS = ("matrix.json","matrix.csv","index.html")
GATES = {
    "coverage":"Complete reviewed submission for the exact load and every replicate missing.",
    "judge":"Independent post-freeze challenge, evidence custody and reproducible adjudication required.",
    "policy":"Scoring, penalties, class, comparison and appeal policy not ratified.",
    "isolation":"Trusted-process checks do not validate the proposed isolation boundary.",
    "meter":"Matched independent operation, memory, clock and energy accounting required.",
    "biology":"Empirical units, disjoint specimens and accepted measured references required.",
    "identity":"Source, hardware, declared learning and memory regimes need independent verification.",
}
COMMON = ("coverage","judge","policy","isolation","identity")
# A related artifact is not evidence for the requested D1 cell.
EVIDENCE = {
    "alpha":"paired.csv", "P1":"p1.json", "M1":"m1.json",
    "X1":"extreme-demo/core/report.json", "X2":"extreme-demo/x2.json",
    "AV2":"extreme-demo/agreement.json", "AV2input":"extreme-demo/agreement-input.json",
    "TS2":"extreme-demo/temporal-stream.json",
    "HR2":"extreme-demo/horizon-random.json",
    "CR1":"extreme-demo/causal.json", "HR1":"extreme-demo/horizon.json",
    "X3":"extreme-demo/x3.json", "KX1":"extreme-demo/kx1.json",
    "CX1":"extreme-demo/cx1.json", "SX1":"extreme-demo/sx1.json",
    "GI1":"extreme-demo/gi1.json", "GI2":"extreme-demo/gi2.json",
    "DB1":"extreme-demo/db1.json", "DB2":"extreme-demo/db2-fit.json",
    "DB3":"extreme-demo/db3-census.json", "AX1":"address-composition.json",
    "CO2":"compute-fixed-input.json","CS1":"composition-spatial.json",
    "TS1":"causal-streams.json","AV1":"av1.json","scale":"frontier-scale.json",
    "EM1":"nec-meter-example/meter.json", "EM2":"nec-observer-example/pairs.json",
    "D2":"nec-bns-example/summary.json", "MD1":"nec-disclosure-example/summary.json",
    "CX2":"nec-custom-example/summary.json","CX3":"nec-custom-example/repeat.json",
}
# match describes only the relationship of the proxy to the target.
# level: same ordinal, load: same numerical size. Neither grants coverage.
MAP = {}


def add(keys, match, refs, gap):
    for name in keys.split():
        must(name not in MAP)
        MAP[name] = (match, refs.split(), gap)


add("cold","component","CX1 KX1","First exposure on lookup tasks only.")
add("online","component","P1","Teaching controls on a smaller stream.")
add("few_shot","legacy","alpha","Earlier seven-level task only.")
add("unlabeled","component","M1","Label-free assignment probe, different metric.")
add("immediate final","load","CX1","One task-count experiment reused at three levels.")
add("acquisition direct delayed interference correction persistence","load","KX1",
    "Explicit indexed memory. A repeated size is not a new level or replicate.")
add("rules","component","X2 GI2","Known algebra or grammar with restricted hypotheses.")
add("composition","level","X3","96 examples per world with public permutations.")
add("causal","level","CR1","Known invertible binary pairs. Binding load varies, graph depth stays fixed.")
add("generalization","level","GI1 GI2","GI1 uses an additive prior. GI2 has one setting.")
add("transfer","component","AX1 KX1","Limited operand or program transfer with storage priors.")
add("temporal","level","TS2 TS1","Known difference rule. Driven sequence is supplementary. TS1 used seven levels.")
add("spatial","legacy","CS1","Seven geometry levels only.")
add("joint","level","AV1 AV2 AV2input","AV1 synthetic levels. AV2 crosses 24 clips and 24 images without natural alignment.")
add("waveform","component","SX1 AV2 AV2input","AV2 reuses two SX1 words. No 12-level waveform calibration.")
add("reversal","level","GI1 CS1","Paired shifts on a known algebra, no broad reversal transfer.")
add("drift","component","X2","Within-stream stages are not independent difficulty levels.")
add("budget","component","CO2","Fixed-input compute diagnostic with engineering operation units.")
add("voltage events","stopped","DB2 DB3","Measured pilots stopped before any held voltage metric.")
add("spines","synthetic","DB1","Artificial amplitudes. No paired measured spine voltages.")
add("noise","legacy","alpha","Earlier noise task only. No dedicated matched D1 noise panel.")
add("fault","component","X2","Explicitly injected table damage under a limited fault policy.")
add("ready update sustained","component","X1 EM1 EM2","Clocks available on other workloads or processes.")
add("inference learning","component","scale EM1 EM2","Incomplete accounting. No attributable joules.")
add("width","width","scale","Only isolated widths, no synchronized workload ratio at each level.")
add("horizon","level","HR1 HR2","HR1 table timings only. HR2 adds four random-read loads outside the grid.")
add("integrated","level","X1 D2","No uninterrupted 12,000-decision Grand receipt. NEC is separate.")


def validate(data):
    """Check evidence used for load/level alignment before generating a lock."""
    def grid(key, rows, a, b, xs, ys, count):
        expected = Counter({(x,y):count for x in xs for y in ys})
        must(Counter((r[a],r[b]) for r in rows)==expected,key+" evidence drift")

    must(set(data)==set(EVIDENCE))
    for k,v in data.items():
        if k!="alpha":
            must(type(v) is dict and v.get("official",False) is False and v.get("bns") is None)
    legacy = data["alpha"]
    for name in ("few_shot","noise"):
        must({int(r["level"]) for r in legacy if r["axis"]==name and r["status"]=="tested"}
             ==set(range(1,8)))
    levels = range(1,13)
    grid("X1", [r for r in data["X1"]["rows"] if r["track"]=="grand"],
         "level","world",levels,range(5),2)
    random_read = data["HR2"]
    must(random_read["eligible"] is False and random_read["score"] is None)
    must([r["k"] for r in random_read["loads"]]==[64,128,256,512])
    for load in random_read["loads"]:
        must([c["world"] for c in load["cells"]]==list(range(5)))
        for c in load["cells"]:
            must(c["k"]==load["k"] and set(c["trials"])=={"ordered","random"})
            for kind,trial in c["trials"].items():
                exp,rows = trial["exposure"],trial["results"]
                must(exp["schedule"]==kind and exp["k"]==c["k"])
                must(sum(exp["positions"])==sum(exp["ages"])==sum(exp["slots"])==1000)
                must(len(rows)==8 and rows["exact"]["hits"]==1000 and rows["blank"]["hits"]==0)
                must(rows["capped"]["hits"]==sum(exp["positions"][-128:]))
                for arm,r in rows.items():
                    must(r["reads"]==2000 and r["writes"]==8*c["k"] and r["n"]==1000)
                    if arm in ("exact","capped","blank"):
                        must(r["hits"]+r["correct_defaults"]==r["correct"])
                    else:
                        must(r["hits"] is None and r["correct_defaults"] is None)
    crossed, source = data["AV2"],data["AV2input"]
    must(crossed["inputs"]==digest(source) and source["exact_overlap"]==0)
    must(crossed["eligible"] is False and crossed["score"] is None)
    must(crossed["pairs"]==576 and crossed["images"]==crossed["speakers"]==24)
    must([r["prefix_ms"] for r in crossed["rows"]]==[50,100,200,300,500,1000])
    for r in crossed["rows"]:
        must(set(r["routes"])=={"raw","spectrum","padding"})
        for route in r["routes"].values():
            ac,vc = [sum(m[i][i] for i in range(2)) for m in (route["audio"],route["image"])]
            cases = route["conditions"]
            must(cases["joint"]["correct"]==ac*vc+(24-ac)*(24-vc))
            for mask in ("zero_audio","zero_image","both_zero"):
                must(cases[mask]["correct"]==288 and cases[mask]["n"]==576)
    timed = data["TS2"]
    grid("TS2",timed["cells"],"level","world",levels,range(5),1)
    must(timed["eligible"] is False and timed["score"] is None)
    must(timed["symmetry"]["best_unordered"]==48)
    for c in timed["cells"]:
        must(set(c["tracks"])=={"temporal","sequence"})
        must(len({r["symbols"] for track in c["tracks"].values() for r in track.values()})==1)
        for name,track in c["tracks"].items():
            must(len(track)==8 and track["ring"]["correct"]==1000)
            for r in track.values():
                must(r["level"]==c["level"] and r["world"]==c["world"] and r["track"]==name)
                must(r["n"]==1000 and r["calls"]==r["lag"]+1001)
                must(r["status"]=="tested" and r["eligible"] is False)
    horizon = data["HR1"]
    must(horizon["eligible"] is False and horizon["score"] is None)
    must([level["level"] for level in horizon["levels"]]==list(levels))
    for level in horizon["levels"]:
        must(level["sha256"]==digest({k:v for k,v in level.items() if k!="sha256"}))
        must([c["world"] for c in level["cells"]]==list(range(5)))
        for c in level["cells"]:
            must(c["level"]==level["level"] and c["idle"]==[True,True])
            must(c["horizons"]==[100,100*2**((c["level"]+1)//2)])
            must(c["sha256"]==digest({k:v for k,v in c.items() if k!="sha256"}))
            must(len({r["targets"] for r in c["rows"]})==1)
            grid("HR1",c["rows"],"h","regime",c["horizons"],["unique","overwrite"],5)
            for h in c["horizons"]:
                for condition in ("unique","overwrite"):
                    runs = [r for r in c["rows"] if r["h"]==h and r["regime"]==condition]
                    must(len({r["inputs"] for r in runs})==1)
                    must({r["arm"] for r in runs}=={"bounded","sized","counter","lag","latest"})
                    for r in runs:
                        must(r["events"]==2000+h and r["n"]==1000)
                        must(r["peak_bytes"]>0 and r["wall_ns"]>r["ready_ns"]>0)
                        must(sum(map(sum,r["confusion"]))==r["n"])
    causal = data["CR1"]
    grid("CR1",causal["rows"],"level","world",levels,range(5),1)
    must(causal["eligible"] is False and causal["score"] is None)
    for r in causal["rows"]:
        must(r["n"]==1000 and r["pairs"]==2*r["level"])
        must(r["sibling_hits"]==[1000,2000,4000])
        must(len(r["confusion"])==8)
        for arm,m in r["confusion"].items():
            must(len(m)==4 and all(len(line)==4 for line in m))
            must(sum(map(sum,m))==1000)
            must(sum(m[i][i] for i in range(4))==r["correct"][arm])
    grid("GI1",data["GI1"]["cells"],"level","index",levels,range(20),1)
    grid("X3",data["X3"]["rows"],"level","world",levels,range(5),1)
    must(all(r["n"]==96 for r in data["X3"]["rows"]))
    grid("AV1",data["AV1"]["rows"],"level","world",levels,range(5),6)
    grid("CX1",data["CX1"]["rows"],"tasks","world",(10,100,1000,10000),range(5),9)
    must(all("immediate" in r and "final" in r for r in data["CX1"]["rows"]))
    kx = data["KX1"]
    grid("KX1",kx["rows"],"n","world",[10**i for i in range(2,7)],range(5),1)
    for r in kx["rows"]:
        must(kx["restored"][f"{r['n']}-{r['world']}.bin"]==r["payload"])
        must(set(base.PLAN["knowledge"][2].split())-{"persistence"} <= r["outcomes"].keys())
    widths = sorted(r["resources"]["hidden_units"] for r in data["scale"]["rows"])
    must(widths==[32,128,512,2048,8192,32768])
    must(all(r["resources"]["energy_j"] is None for r in data["scale"]["rows"]))
    for k in ("DB2","DB3"):
        must(data[k]["status"]=="unavailable")
    must(data["DB1"]["score"] is None)
    for k in ("D2","CX2"):
        must(data[k]["candidate"] is None and not data[k]["eligible"])
        arms = data[k]["nec"]["arms"]
        must(set(arms)==set("ABCDSZR") and all(len(a["stages"])==5 for a in arms.values()))
    must(data["CX3"]["repeatable"] is True and data["CX3"]["rows"]["ticks"]==257380)
    return widths


def hash_text(raw):
    return sha256(raw.replace(b"\r\n",b"\n")).hexdigest()


def package_sources(package):
    items = [x.name for x in package.iterdir() if x.name.endswith(".py")]
    items += ["schemas/"+x.name for x in package.joinpath("schemas").iterdir()
              if x.name.endswith(".schema.json")]
    return {k:hash_text(package.joinpath(k).read_bytes()) for k in sorted(items)}


def snapshot(root):
    root = safe_path(root)
    raw = {}
    evidence = {}
    for k,path in EVIDENCE.items():
        payload = regular(safe_path(root/"docs"/path),LIMIT)
        raw[k] = hash_text(payload)
        if k=="alpha":
            evidence[k] = list(csv.DictReader(StringIO(payload.decode())))
        else:
            evidence[k] = loads(payload)
    package = root/"bioneuron_bench"
    for file in package.glob("*.py"):
        safe_path(file)
    for file in (package/"schemas").glob("*.schema.json"):
        safe_path(file)
    sources = package_sources(package)
    must(sources==package_sources(files("bioneuron_bench")), "checkout/package mismatch")
    return dict(version="SC1",reference_sha256=digest(base.reference()),
                package=sources,receipts=raw,widths=validate(evidence))


def locked(root=None):
    raw = files("bioneuron_bench").joinpath("schemas",LOCK).read_bytes()
    lock = loads(raw)
    must(lock["version"]=="SC1" and lock["reference_sha256"]==digest(base.reference()))
    must(lock["package"]==package_sources(files("bioneuron_bench")),"evaluator source drift")
    must(set(lock["receipts"])==set(EVIDENCE))
    if root is not None:
        must(canonical(snapshot(root))==canonical(lock),"checkout evidence drift")
    return lock


def build(lock):
    ref = base.reference()
    must(digest(ref)==lock["reference_sha256"])
    groups = defaultdict(list)
    for cell in ref["cells"]:
        groups[cell["category"],cell["test"],cell["level"]].append(cell)
    must(len(groups)==444 and len(ref["cells"])==2220)
    must(set(MAP)=={key[1] for key in groups} and len(MAP)==37)
    rows = []
    domains = defaultdict(Counter)
    for (cat,test,level),cells in groups.items():
        domain = base.PLAN[cat][1]
        must([c["replicate"] for c in cells]==list(range(5)))
        specs = [{k:v for k,v in c.items() if k not in base.CELL} for c in cells]
        must(all(canonical(v)==canonical(specs[0]) for v in specs))
        match,refs,gap = MAP[test]
        if match=="width":
            match = "load" if specs[0]["size"] in lock["widths"] else "component"
        blockers = list(COMMON)
        if domain in ("efficiency","scalability"):
            blockers.append("meter")
        if domain=="biological":
            blockers.append("biology")
        domains[domain][match] += 1
        rows.append(dict(domain=domain,category=cat,test=test,level=level,
                         required=specs[0],required_replicates=list(range(5)),
                         receipt_refs=refs,relation=match,gap=gap,
                         arithmetic="implemented",full_endpoint="unsupported",
                         verified_replicates=[],blockers=blockers))
    return dict(version="SC1",protocol=ref["version"],official=False,eligible=False,
                lock_sha256=digest(lock),reference_sha256=lock["reference_sha256"],
                required_replicate_rows=len(ref["cells"]),verified_replicate_rows=0,
                gates=GATES,rows=rows,domains=domains,
                evidence={k:dict(path="docs/"+v,sha256_lf=lock["receipts"][k])
                          for k,v in EVIDENCE.items()},
                supplementary=dict(protocol="D2",relation="component",
                    receipt_refs=["D2","MD1","CX2","CX3"],stages=5,arms=7,
                    note="Continuous public example only. No addition to D1 inventory."))


LEGEND = {
    "level":"Related proxy at the same level number. No equivalence of task, exposure or judge.",
    "load":"Related run at this item count or width. Reused sizes do not add independent runs.",
    "component":"A component ran on a different protocol. No matching level is asserted.",
    "legacy":"Earlier seven-level control. No conversion between difficulty ladders.",
    "synthetic":"Unitless engineering calibration only.",
    "stopped":"Measured attempt ended before held evaluation.",
    "unsupported":"No qualifying implementation identified for this endpoint or type of comparison.",
}


def csv_bytes(result):
    stream = StringIO()
    w = csv.writer(stream,lineterminator="\n")
    keys = ("domain","category","test","level","relation","arithmetic","full_endpoint")
    w.writerow((*keys,"required_json","replicate_ids","verified_ids","receipts","blockers","gap"))
    for row in result["rows"]:
        w.writerow([*(row[k] for k in keys),canonical(row["required"]).decode(),
                    " ".join(map(str,row["required_replicates"])),
                    " ".join(map(str,row["verified_replicates"])),
                    " ".join(row["receipt_refs"])," ".join(row["blockers"]),row["gap"]])
    return stream.getvalue().encode()


def html_bytes(r):
    parts = ['<!doctype html><html lang="en"><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width,initial-scale=1">',
             '<title>Public coverage · SC1</title>',
             '<style>body{font:1rem/1.55 system-ui;color:#153731;max-width:76rem;margin:auto;padding:1rem}'
             'a{color:#09559a}table{border-collapse:collapse}th,td{padding:.5rem;border:1px solid #849693;'
             'text-align:left;vertical-align:top}caption{font-weight:bold;text-align:left;padding:.5rem 0}'
             'section{overflow:auto}h2{margin-top:2rem}code{overflow-wrap:anywhere}</style><body>',
             '<h1>Public coverage · BNS13-D1</h1>',
             '<p><strong>Experimental. No official ranking.</strong> All 444 endpoint-level rows have '
             'arithmetic support. None has a complete independently judged endpoint. '
             'No accepted evidence for the required 2,220 replicate rows is recorded here.</p>',
             '<p><a href="matrix.json">JSON inventory</a> · <a href="matrix.csv">CSV inventory</a></p>',
             '<h2>How to read the evidence</h2><dl>']
    for key,label in LEGEND.items():
        parts.append(f"<dt><b>{key}</b></dt><dd>{escape(label)}</dd>")
    parts.append("</dl><nav aria-label='Domains'>")
    for name in r["domains"]:
        parts.append(f'<a href="#{name}">{name.title()}</a> ·')
    parts.append('<a href="#gates">Release blockers</a></nav>')
    for name in r["domains"]:
        parts.append(f'<h2 id="{name}">{name.title()}</h2><section tabindex="0" aria-label="{name}">'
                     '<table><caption>Related checks by endpoint and level</caption>'
                     '<thead><tr><th scope="col">Category / endpoint</th><th scope="col">Levels</th>'
                     '<th scope="col">Relation</th><th scope="col">Evidence IDs</th>'
                     '<th scope="col">Coverage gap</th></tr></thead><tbody>')
        groups = defaultdict(list)
        for x in r["rows"]:
            if x["domain"]==name:
                groups[x["category"],x["test"],x["relation"],tuple(x["receipt_refs"]),x["gap"]].append(x["level"])
        for (cat,key,relation,ids,gap),levels in groups.items():
            level_text = "1–12" if len(levels)==12 else ", ".join(map(str,levels))
            parts.append(f'<tr><th scope="row">{cat} / {key}</th><td>{level_text}</td>'
                         f'<td>{relation}</td><td>{", ".join(ids) or "None"}</td><td>{escape(gap)}</td></tr>')
        parts.append("</tbody></table></section>")
    parts.append('<h2>Supplementary D2</h2><p>Five stages, seven arms. D2, MD1, CX2 and CX3 are '
                 'development examples outside the D1 denominator.</p>'
                 '<h2 id="gates">Release blockers</h2><ul>')
    for k,v in r["gates"].items():
        parts.append(f"<li><b>{k}</b> · {escape(v)}</li>")
    parts.append('</ul><h2>Evidence IDs and checkout paths</h2><ul>')
    for key,v in r["evidence"].items():
        parts.append(f'<li><b>{key}</b> · <code>{escape(v["path"])}</code></li>')
    parts.append(f'</ul><p>SC1 lock <code>{r["lock_sha256"]}</code></p></body></html>\n')
    return "\n".join(parts).encode()


def artifacts(report):
    return dict(zip(ARTIFACTS,(canonical(report)+b"\n",csv_bytes(report),html_bytes(report))))


def export(report,target):
    path = safe_path(target.parent)/target.name
    must(not path.is_symlink() and not path.exists())
    path.mkdir()
    for name,payload in artifacts(report).items():
        with (path/name).open("xb") as out:
            out.write(payload)


def verify(report,path):
    root = safe_path(path)
    must({p.name for p in root.iterdir()}==set(ARTIFACTS))
    for name,payload in artifacts(report).items():
        raw = regular(safe_path(root/name),LIMIT)
        must(raw.replace(b"\r\n",b"\n")==payload, "report drift")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="mode",required=True)
    sub.add_parser("show")
    for command in ("snapshot","export","verify"):
        parser = sub.add_parser(command)
        parser.add_argument("target",type=Path)
        parser.add_argument("--checkout",type=Path,required=command=="snapshot")
    args = cli.parse_args()
    try:
        if args.mode=="snapshot":
            value = snapshot(args.checkout)
            build(value)
            path = safe_path(args.target.parent)/args.target.name
            must(not path.is_symlink() and path.suffix==".json")
            with path.open("xb") as f:
                f.write(canonical(value)+b"\n")
            print("Review required. Lock digest",digest(value))
            return 0
        report = build(locked(getattr(args,"checkout",None)))
        if args.mode=="export":
            export(report,args.target)
        if args.mode=="verify":
            verify(report,args.target)
        print("SC1 public development | 444 endpoint-level rows | 0/2220 adjudicated replicate rows")
        print("No ranking. D2 is supplementary. Full endpoints unsupported.")
        for domain,summary in report["domains"].items():
            print(domain,dict(summary))
        print("Checked package and", "checkout evidence" if getattr(args,"checkout",None)
              else "embedded inventory only")
        return 0
    except (KeyError,ValueError,TypeError,IndexError,OSError,AttributeError) as exc:
        print(f"Scope check failed ({type(exc).__name__}). Confirm checkout, package and evidence.")
        return 2


if __name__=="__main__":
    raise SystemExit(main())

"""Experimental public Studio. A report is never an official result."""
import argparse
from collections import defaultdict
import csv
from html import escape
import json
import math
from pathlib import Path
import re
import statistics as stats

from . import bns13_report as bns

FIELDS = ("name", "version", "axis", "level", "accuracy")
EXTRA = ("latency_ms", "p95_ms", "p99_ms", "ram_bytes", "vram_bytes",
         "energy_j", "ops", "spikes", "active_fraction", "retention", "learning",
         "neurons", "synapses", "parameters", "capacity_facts", "throughput")
TEXT = ("architecture", "hardware", "overclock", "limitations")
UNITS = {"active_fraction", "retention", "accuracy", "learning"}


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def number(v, upper=1.e23, low=0):
    check(type(v) in (str, int, float), "numeric value expected")
    f = float(v)
    check(math.isfinite(f) and low <= f <= upper, "outside numeric range")
    return f


def label(s):
    check(type(s) is str and 0 < len(s) <= 96 and s.isprintable()
          and s == s.strip() and s[0] not in "=+-@", "invalid label")
    return s


def safe(path, max_bytes=16 << 20):
    check(path.is_file() and not path.is_symlink() and path.stat().st_size <= max_bytes,
          "oversized or unsafe input")
    return path


def unique(pairs):
    d = dict(pairs)
    check(len(d) == len(pairs), "duplicate field")
    return d


def load(path):
    d = json.loads(safe(path).read_bytes(), object_pairs_hook=unique)
    json.dumps(d, allow_nan=False)
    return d


def csvrows(path):
    with safe(path, 256 << 20).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        h = reader.fieldnames or []
        check(h and len(h) == len(set(h)), "duplicate or missing header")
        for i, row in enumerate(reader):
            check(i < 1_000_000 and None not in row and None not in row.values(), "invalid CSV row")
            yield row


def entry(name, version, source, suite):
    return dict(name=label(name), version=label(version), source=source, suite=suite,
                official=False, score=None, candidate=None, metrics={}, details={}, rows=[])


def manual(records, source):
    groups = {}
    seen = set()
    for i, row in enumerate(records):
        check(i < 10000 and type(row) is dict and set(FIELDS) <= row.keys()
              <= set(FIELDS + EXTRA + TEXT), "invalid manual fields")
        name, version, axis = map(label, (row["name"], row["version"], row["axis"]))
        level = number(row["level"], 64, 1)
        check(level.is_integer(), "integral level required")
        key = name, version, axis, level
        check(key not in seen, "duplicate result")
        seen.add(key)
        m = groups.setdefault((name,version), entry(name,version,source,"Declared"))
        r = dict(axis=axis,level=int(level),accuracy=number(row["accuracy"],1))
        for k in EXTRA:
            if row.get(k) not in ("",None):
                r[k] = number(row[k],1 if k in UNITS else 1.e23)
                if k in ("neurons","synapses","parameters","capacity_facts","spikes",
                         "ram_bytes","vram_bytes","ops"):
                    check(r[k].is_integer(),"integer count expected")
        for k in TEXT:
            if row.get(k) not in ("",None):
                v = label(row[k])
                check(m["details"].setdefault(k,v)==v,"mixed metadata")
        latency = [r[k] for k in EXTRA[:3] if k in r]
        check(latency == sorted(latency), "latency quantiles out of order")
        m["rows"].append(r)
    check(groups, "empty input")
    return list(groups.values())


def reviewed(root, plan, review):
    # Reconstruct every artifact, including the original submitted evidence.
    bns.verify(root,bns.read(plan),bns.read(review))
    d = load(root/"result.json")
    meta = d["metadata"]
    model = meta["model"]
    source = ("Synthetic fixture / replay" if meta["profile"]["track"]=="synthetic controls"
              else "Arithmetic replay / review supplied")
    m = entry(model["name"],model["version"],source,d["version"])
    m["candidate"] = d["candidate"]
    m["details"] = dict(evidence=d)
    m["metrics"] = {**meta["measurements"], **{k:model.get(k) for k in
                    ("neurons","synapses","parameters","architecture")}}
    m["metrics"]["hardware"] = meta["machine"]["cpu"]
    m["metrics"]["points"] = {k:v.get("points") for k,v in d["categories"].items()}
    m["categories"] = {k:v["normalized"] for k,v in d["categories"].items()}
    for name,c in d["categories"].items():
        for task,levels in c["levels"].items():
            for i,v in enumerate(levels or [],1):
                m["rows"].append(dict(axis=name+"/"+task,level=i,signed=v))
    return m


def extreme(root):
    d = load(root/"report.json")
    check(d["suite"]=="X1a" and d["official"] is False and d["bns"] is None,
          "expected a public X1a run")
    check(d["feedback"] in ("partial","full","none"), "unknown feedback")
    data = defaultdict(list)
    keys = set()
    for r in d["rows"]:
        name,axis = label(r["model"]),label(r["track"])
        lvl,world = r["level"],r["world"]
        key = name,axis,lvl,world
        check(name in d["models"] and axis in d["tracks"] and type(lvl) is int
              and type(world) is int and 1<=lvl<=12 and 0<=world<5 and key not in keys,
              "duplicate or unknown Extreme cell")
        keys.add(key)
        data[name].append(dict(axis=axis,level=lvl,world=world,accuracy=number(r["accuracy"],1),
             throughput=number(r["events_s"]),ram_bytes=number(r["rss_end"]),
             latency_ms=number(r["prediction"]["p50_ms"]),p95_ms=number(r["prediction"]["p95_ms"]),
             p99_ms=number(r["prediction"]["p99_ms"])))
    check(data and len(keys)==len(d["models"])*len(d["tracks"])*60,"missing cells")
    return [dict(entry(name,"unspecified","Local run / self-reported","X1a"),
                 details={"feedback":d["feedback"],"hardware":d.get("machine"),
                          "raw_report":d},rows=rows) for name,rows in data.items()]


def finish(m):
    rows = m["rows"]
    metrics = m["metrics"]
    check(len(rows)<=10000 and len({r["axis"] for r in rows})<=80,"too many rows")
    for k in (() if m["suite"]=="NEC-D1" else ("accuracy",)+EXTRA):
        a=[r[k] for r in rows if r.get(k) is not None]
        if a:
            metrics[k]=max(a) if k in ("ram_bytes","vram_bytes") else stats.mean(a)
    if "accuracy" in metrics:
        metrics["error_rate"]=1-metrics["accuracy"]
    metrics.update({k:v for k,v in m["details"].items() if k in TEXT and isinstance(v,str)})
    if "categories" not in m:
        axes=sorted({r["axis"] for r in rows})
        m["categories"]={k:stats.mean(r["accuracy"] for r in rows if r["axis"]==k) for k in axes}
    return m


def topology(path):
    data=load(path)
    check(type(data) is dict and set(data)=={"nodes","edges"} and
          1<=len(data["nodes"])<=32 and len(data["edges"])<=256,"invalid graph")
    tags=[label(k) for k in data["nodes"]]
    check(len(tags)==len(set(tags)) and all(type(v) is list and len(v)==2 and
          all(k in tags for k in v) for v in data["edges"]),"invalid edge or nodes")
    return data


def export(out,models,pages):
    raw=dict(version="Studio-D1",official=False,models=models)
    (out/"report.json").write_text(json.dumps(raw,allow_nan=False,ensure_ascii=True,indent=2),
                                    encoding="utf8")
    columns=["name","version","suite","source","candidate","axis","level","world","signed",
             "accuracy",*EXTRA]
    with (out/"rows.csv").open("x",encoding="utf8",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(columns)
        for m in models:
            for row in m["rows"] or [{}]:
                fields={**m,**row}
                values = [fields.get(k) for k in columns]
                for value in values:
                    if isinstance(value,str):
                        check(not value.lstrip().startswith(("=", "+", "-", "@"))
                              and value.isprintable(), "unsafe spreadsheet content")
                writer.writerow(values)
    notes=["Studio D1 | Public experimental report","",
           "Official scores unavailable. Candidate scales differ across protocols.",
           "Manual, imported and local records are declarations. Check source and exposure.",
           "Replay verifies arithmetic only. A supplied review does not authenticate an evaluator.",
           "Mean accuracy weights each row equally except NEC, which uses its 20-world estimator.",
           "Missing metrics stay unavailable. NEC timings summarize test events.",
           "Timing quantiles summarize cells unless labeled as trace statistics.",
           "Hardware and budgets must match before drawing comparative conclusions.",""]
    for m in models:
        notes.extend([f"{m['name']} / {m['version']} / {m['source']} / {m['suite']}",
                      f"Candidate {m['candidate']} | rows {len(m['rows'])}"])
        notes.extend(f"{k} = {json.dumps(v,ensure_ascii=False)}" for k,v in m["metrics"].items())
        for k in ("limitations","failed_experiments","unsupported"):
            if "evidence" in m["details"]:
                notes.append(f"{k} = {m['details']['evidence']['metadata'][k]}")
        notes.append("")
    txt="\n".join(notes)
    (out/"notes.txt").write_text(txt,encoding="utf8")
    (out/"report.md").write_text("# Studio D1\n\n![Summary](summary.png)\n\n"
        + "\n".join("    "+x for x in notes)+"\n\n[Full report](report.pdf) · [Evidence](report.json)\n",
        encoding="utf8")
    html=('<!doctype html><html lang="en"><meta charset="utf-8"><title>Studio D1</title>'
          '<style>body{background:#e9eff4;color:#152f45;font:16px system-ui;margin:auto;max-width:1170px}'
          'img{width:100%;display:block;margin:20px auto}pre{white-space:pre-wrap;overflow-wrap:anywhere}'
          '@media print{img{break-after:page}}</style><h1>Studio D1 · Experimental</h1>'
          '<a href="report.pdf">PDF</a> · <a href="rows.csv">CSV</a> · <a href="report.json">JSON</a>'
          +''.join(f'<img src="{p}.svg" alt="Report page {i+1}">' for i,p in enumerate(pages))
          +'<pre>'+escape(txt)+'</pre></html>')
    (out/"index.html").write_text(html,encoding="utf8")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--input",type=Path,action="append",default=[])
    p.add_argument("--manual",nargs=3,action="append",default=[],metavar=("NAME","VERSION","ACCURACY"))
    p.add_argument("--topology",type=Path)
    p.add_argument("--extreme",type=Path,action="append",default=[])
    p.add_argument("--run-extreme",choices=["none","partial","full"])
    p.add_argument("--bns",type=Path,nargs=3,action="append",default=[],
                   metavar=("BUNDLE","PRECOMMIT","REVIEW"))
    p.add_argument("--nec",type=Path)
    args=p.parse_args()
    try:
        check(not args.out.exists(),"new output directory required")
        models=[]
        for a,b,c in args.manual:
            models.extend(manual([dict(name=a,version=b,accuracy=c,level=1,axis="overall")],"Manual"))
        for path in args.input:
            check(path.suffix in (".csv",".json"),"expected CSV or JSON")
            records=csvrows(path) if path.suffix==".csv" else load(path)
            models.extend(manual(records,"Imported / self-reported"))
        for src in args.bns:
            models.append(reviewed(*src))
        for path in args.extreme:
            models.extend(extreme(path))
        trace=None
        if args.nec:
            from .studio_nec import intake
            m,trace=intake(args.nec)
            models.extend(m)
        if args.run_extreme:
            from .extreme import run
            run(out=args.out/"run",feedback=args.run_extreme)
            models.extend(extreme(args.out/"run"))
        check(1<=len(models)<=12,"one to twelve models required")
        if args.topology:
            check(len(models)==1 and models[0]["suite"]=="Declared","graph requires one declared model")
            models[0]["graph"]=topology(args.topology)
        for m in models:
            finish(m)
        from .studio_charts import render
        args.out.mkdir(parents=True,exist_ok=bool(args.run_extreme))
        export(args.out,models,render(args.out,models,trace))
    except ImportError:
        p.error("Studio graphics require the optional matplotlib dependency")
    except (KeyError,TypeError,ValueError,OSError,OverflowError,IndexError,RecursionError,csv.Error) as e:
        p.error("Cannot export report. Check inputs and output path. "+str(e)[:160])


if __name__=="__main__":
    main()

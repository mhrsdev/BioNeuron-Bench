"""Stable software for provisional development evidence."""
import csv
from hashlib import sha256
from html import escape
from io import StringIO
from pathlib import Path
import math
import tempfile

from . import bns13 as base, nec_bns as d2, nec_disclosure as memory
from . import participant as tasks, participant_streams as streams, participant_continual as edits
from .nec_bns_report import export
from . import challenges
from .nec_world import STAGES
from .nec_release import regular, safe_path

VERSION = "1.1.0"
TRACKS = {"stress":"Transfer, reasoning and shortcut controls", "nec": "Five-stage NEC", "reason": "Intervention and variable horizon",
          "time": "Temporal order and autonomous sequence", "edit": "Continual learning and revision"}
REPORTS = {"index.html", "report.md", "summary.json", "scores.csv"}


def package(result, sources=None, provenance=None):
    nec = result["nec"]
    base.must(nec is not None and not result["eligible"] and result["bns"] is None)
    scored = result["candidate"] is not None
    base.must(scored == (provenance is not None))
    categories = {key: dict(maximum=weight, domain=domain,
                            points=result["categories"][key]["points"] if scored else None)
                  for key,(weight,domain,_) in base.PLAN.items()}
    domains = {key: result["domains"][key]["per_1000"] if scored else None for key in base.DOMAINS}
    return dict(software=VERSION, formula=result["version"], official=False, eligible=False,
                bns=None, reference_packets=sources, reviewed=provenance,
                provisional=result["candidate"], maximum=sum(r["maximum"] for r in categories.values()),
                uncapped=result["uncapped"], cap=result["cap"], interval=result["interval"],
                categories=categories, domains=domains, blockers=result["blockers"],
                stages=[dict(name=name,**row) for name,row in zip(STAGES,nec["arms"]["A"]["stages"],strict=True)],
                nec_signed=math.fsum(nec["groups"])/5, nec_groups=nec["groups"],
                controls={key:r["signed"]["mean"] for key,r in nec["arms"].items()},
                integrated=result.get("integrated"), trace_sha256=result["trace_sha256"])


def render(data):
    def fmt(value):
        return "Unavailable" if value is None else f"{value:,.4f}"
    title = "BioNeuron-Bench "+VERSION
    score = "Provisional D2 · "+fmt(data["provisional"])+" / 100,000"
    notice = "Unranked. No official award. Missing observations stay unavailable."
    html = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>'+title+'</title>',
            '<meta name="viewport" content="width=device-width,initial-scale=1">',
            '<style>body{font:16px/1.55 system-ui;color:#123540;margin:3% auto;padding:1rem;max-width:62rem}'
            'h1,h2{line-height:1.2}strong{color:#07645c;font-size:1.25em}section{overflow:auto}'
            'table{width:100%;border-collapse:collapse}td,th{border-bottom:1px solid #d4e2e0;text-align:left;'
            'padding:.55rem;font-variant-numeric:tabular-nums}th{background:#e6f4f2}a{color:#075c65}'
            'meter{display:block;min-width:9rem;width:100%;height:1.3rem}li{margin-block:.4rem}</style>',
            '<body><h1>'+title+'</h1><strong>'+score+'</strong><p>'+notice+'</p>']
    md = ["# "+title,"",score,"",notice,""]
    buf = StringIO()
    writer = csv.writer(buf,lineterminator="\n")
    writer.writerow(["group","name","value","maximum","minimum"])
    def table(group, entries):
        md.extend(["## "+group,"","| Measure | Value | Range |","|---|---:|---|"])
        html.append('<h2>'+group+'</h2><section><table><tr><th>Measure</th><th>Value</th><th>Range</th></tr>')
        for name,value,low,high in entries:
            writer.writerow([group,name,value,high,low])
            label = f"{low} to {high}"
            plot = "" if value is None else f'<meter aria-label="{escape(name)}" min="{low}" max="{high}" value="{value}"></meter>'
            html.append(f'<tr><td>{escape(name)}</td><td>{fmt(value)}</td><td>{label}{plot}</td></tr>')
            md.append(f"| {name} | {fmt(value)} | {label} |")
        html.append('</table></section>')
        md.append("")
    table("NEC · calibrated signed excess",[(s["name"],s["signed"],-1,1) for s in data["stages"]])
    table("NEC · balanced accuracy",[(s["name"],s["balanced"],0,1) for s in data["stages"]])
    table("NEC · arms",[(k,v,-1,1) for k,v in data["controls"].items()])
    table("Overall NEC", [("Five-stage mean",data["nec_signed"],-1,1)])
    table("Domains",[(k,v,0,1000) for k,v in data["domains"].items()])
    table("Category points",[(k,v["points"],0,v["maximum"]) for k,v in data["categories"].items()])
    table("Total",[("Uncapped",data["uncapped"],0,100000),("Weakest-category cap",data["cap"],0,200000),
                   ("Provisional D2",data["provisional"],0,100000)])
    notes = ["A is primary. Z always answers zero. R always abstains. S discards the rest update.",
             "Grand uses equal shares of the original 12-level result and the five-stage NEC result.",
             "The weakest category limits the total. Reference tracks do not fill missing D1 measurements."]
    for note in notes+data["blockers"]:
        html.append("<p>"+escape(note)+"</p>")
        md.extend([note,""])
    if data["reference_packets"]:
        for key,title in TRACKS.items():
            html.append(f'<p><a href="{key}/index.html">{title}</a></p>')
            md.append(f"- [{title}]({key}/report.md)")
    return {"summary.json":base.canonical(data)+b"\n","scores.csv":buf.getvalue().encode(),
            "index.html":("\n".join(html)+"</body></html>\n").encode(),
            "report.md":("\n".join(md)+"\n").encode()}


def write(out, result):
    for name,raw in render(result).items():
        with (out/name).open("xb") as f:
            f.write(raw)
    return result


def source():
    return sha256(d2.files("bioneuron_bench").joinpath("nec_adapter.py").read_bytes()).hexdigest()


def evaluate(out):
    out.mkdir(parents=True,exist_ok=False)
    panel = d2.run_panel(out/"nec",d2.Adapter,d2.Sham,source())
    result = d2.calculate(panel)
    export(result,out/"nec")
    script = out/"continual.py"
    script.write_bytes(edits.STARTER)
    receipts = dict(nec=base.digest(panel),stress=challenges.export(out/"stress",challenges.evaluate()),
                    reason=tasks.run(out/"reason",tasks.Passive,tasks.hr.Signed,source=None),
                    time=streams.run(out/"time",streams.Driven,streams.Autonomous,source=None),
                    edit=edits.run(out/"edit",lambda protocol,seed: edits.Admitted(protocol),script))
    return write(out,package(result,receipts))


def verify(out):
    root = safe_path(out)
    base.must({p.name for p in root.iterdir()} == REPORTS | set(TRACKS) | {"continual.py"})
    script = safe_path(root/"continual.py")
    base.must(regular(script,65536)==edits.STARTER)
    panel = base.loads(regular(safe_path(root/"nec/panel.json"),4*2**20))
    base.must(panel["scope"]=="development" and panel["model_sha256"]==source())
    result = d2.calculate(panel)
    trace = safe_path(root/"nec/trace.jsonl.gz")
    regular(trace,64*2**20)
    memory.replay(panel,trace)
    with tempfile.TemporaryDirectory() as folder:
        export(result,folder)
        expected = {p.name:p.read_bytes() for p in Path(folder).iterdir()}
        base.must({p.name for p in (root/"nec").iterdir()}==set(expected)|{"panel.json","trace.jsonl.gz"})
        for key,value in expected.items():
            base.must(regular(safe_path(root/"nec"/key),8*2**20)==value)
    receipts = dict(nec=base.digest(panel),stress=challenges.replay(root/"stress"),reason=tasks.verify(root/"reason"),
                    time=streams.verify(root/"time"),edit=edits.verify(root/"edit",script))
    data = package(result,receipts)
    for key,raw in render(data).items():
        base.must(regular(safe_path(root/key),8*2**20)==raw)
    return data


def score(bundle,trust,pin,out):
    from . import nec_release as rg
    config, blobs = rg.snapshot(bundle,trust,pin)
    base.must(config["scope"]=="review")
    evidence = rg.gate(config,blobs)
    def get(name):
        return base.loads(blobs[name+".json"])
    d1 = tuple(get(k) for k in ("submission","base_plan","base_review"))
    result = d2.calculate(get("panel"),d1,get("d2_plan"),get("d2_review"))
    base.must(result["candidate"] is not None and result["trace_sha256"]==evidence["trace_sha256"])
    result["blockers"] = evidence["blockers"]
    data = package(result,provenance=dict(trust_sha256=pin,review_sha256=evidence["review_sha256"],
                   identity=evidence["resources"]["identity"],d1_sha256=result["d1_sha256"]))
    out.mkdir(parents=True,exist_ok=False)
    return write(out,data)

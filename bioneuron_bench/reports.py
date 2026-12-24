"""Static, escaped audit bundle. No JavaScript or network dependency."""
import csv
import hashlib
import html
import json
from pathlib import Path
from .engine import interval


def write(report,directory):
    root = Path(directory)
    root.mkdir(parents=True,exist_ok=False)
    (root/"report.json").write_text(json.dumps(report,allow_nan=False),encoding="utf8")
    groups = {}
    with (root/"runs.csv").open("w",newline="",encoding="utf8") as fp:
        out = csv.writer(fp)
        out.writerow(["axis","level","width","index","status","accuracy","balanced_accuracy",
                      "chance","quality","ready_median_ms","samples_s","confusion"])
        for r in report["results"]:
            base = r["axis"],r["level"],r["width"]
            groups.setdefault(base,[]).append(r)
            out.writerow([*base,r["index"],r["status"],r.get("accuracy"),r.get("balanced_accuracy"),
                          r.get("chance"),r.get("quality"),r.get("ready",{}).get("p50_ms"),
                          r.get("examples_s"),json.dumps(r.get("matrix"))])
    with (root/"observations.csv").open("w",newline="",encoding="utf8") as fp:
        out = csv.writer(fp)
        out.writerow(["axis","level","width","index","trial","phase","prediction","label",
                      "scored","feedback","prediction_ns","end_to_end_ns","learn_ns"])
        for r in report["results"]:
            out.writerows([r["axis"],r["level"],r["width"],r["index"],*row] for row in r.get("rows",[]))
    name = html.escape(report["config"]["name"])
    parts = [f"""<!doctype html><html lang="en"><meta charset=utf-8>
<title>Development report · {name}</title>
<style>body{{font:16px system-ui;color:#203645;margin:3rem auto;padding:0 1rem;max-width:75rem}}
td,th{{padding:.65rem;text-align:left;border-bottom:1px solid #d8e2e4}}
table{{border-collapse:collapse;width:100%}}meter{{accent-color:#167c6b}}a{{color:#116099}}</style>
<h1>{name}</h1><p>Public development run · No official score</p>
<p><a href="runs.csv">Runs &amp; confusion</a> · <a href="observations.csv">Prediction sequence</a>
 · <a href="report.json">Full telemetry</a></p>
<p>Balanced accuracy across seeds with 95% percentile intervals. Chance is 50% in binary tasks.
Missing mechanisms and audited costs do not receive a score.</p>
<table><thead><tr><th>Exercise</th><th>Level</th><th>Width</th><th>Accuracy</th><th>Interval</th><th>Query progress</th></tr></thead><tbody>"""]
    for (axis,level,width),runs in groups.items():
        parts.append(f"<tr><th>{html.escape(axis)}</th><td>{level}</td><td>{width}</td>")
        if any(r['status']!='tested' for r in runs):
            states = ", ".join(sorted(set(r['status'] for r in runs)))
            parts.append(f'<td colspan="3">{states}</td></tr>')
            continue
        ci = interval([r['balanced_accuracy'] for r in runs])
        correct = [[row[2]==row[3] for row in r['rows'] if row[4]] for r in runs]
        curve = [sum(v)/len(v) for v in zip(*correct)]
        points = " ".join(f"{110*i/len(curve):.2f},{29-28*sum(curve[:i])/i:.2f}"
                          for i in range(1,len(curve)+1))
        parts.append(f"""<td>{ci['mean']:.1%}</td><td>{ci['low']:.1%}–{ci['high']:.1%}</td>
<td><svg width="112" height="31" aria-label="Cumulative raw accuracy">
<path d="M0 15H110" stroke="#a9b6bb"/><polyline points="{points}" fill="none" stroke="#096452"/></svg></td></tr>""")
    parts.append("</tbody></table></html>")
    (root/"index.html").write_text("".join(parts),encoding="utf8")
    manifest = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in root.iterdir()}
    (root/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf8")


def verify(directory):
    """Check public artifact hashes and recompute trial metrics. No code loading."""
    from .engine import outcome, seed_pair
    from .tasks import AXES
    import numpy as np
    from tempfile import TemporaryDirectory
    from .tasks import generate
    root = Path(directory)
    manifest = json.loads((root/"manifest.json").read_bytes())
    if set(manifest)!={"report.json","observations.csv","runs.csv","index.html"}:
        raise ValueError("invalid manifest")
    for f,h in manifest.items():
        if hashlib.sha256((root/f).read_bytes()).hexdigest()!=h:
            raise ValueError("digest mismatch")
    r = json.loads((root/"report.json").read_bytes())
    if r["official"] is not False or any(x is not None for x in r["scores"].values()):
        raise ValueError("unrecognized award")
    c = r["config"]
    expected = [(a,l,i,w) for a in c["axes"] for l in c["levels"] for i in range(c["seeds"])
                for w in ((16,64,256) if a=="scalability" else (16,))]
    if len(expected)!=len(r["results"]) or not 5<=c["seeds"]<=100:
        raise ValueError("wrong cell count")
    tested = 0
    pairs = []
    for key,m in zip(expected,r["results"]):
        if tuple(m[f] for f in ("axis","level","index","width"))!=key:
            raise ValueError("schedule mismatch")
        a,l,i,w = key
        data,model = seed_pair(a,l,i)
        pairs.append([data,model])
        if (data,model)!=(m["data_seed"],m["model_seed"]):
            raise ValueError("seed mismatch")
        if m["status"] in ("unsupported","failed"):
            continue
        if m["status"]!="tested":
            raise ValueError("unknown state")
        source = generate(a,l,data,w)
        rows = m["rows"]
        if len(source)!=len(rows):
            raise ValueError("missing trials")
        stream = hashlib.sha256()
        for j,(t,row) in enumerate(zip(source,rows)):
            if len(row)!=9 or type(row[2]) is not int or row[2] not in (0,1):
                raise ValueError("invalid decision")
            stream.update(np.asarray(t.x,dtype="<f8").tobytes())
            stream.update(f"/{t.target}/{t.phase}/{int(t.feedback)}/{int(t.score)}".encode())
            if row[:2]!=[j,t.phase] or row[3:6]!=[t.target,int(t.score),int(c["feedback"] and t.feedback)]:
                raise ValueError("trial mismatch")
        if m["stream_hash"]!=stream.hexdigest():
            raise ValueError("different input stream")
        labels = [t.target for t in source if t.score]
        pred = [row[2] for row in rows if row[4]]
        if any(m[k]!=v for k,v in outcome(labels,pred,2).items()):
            raise ValueError("outcome mismatch")
        tested += 1
    if hashlib.sha256(json.dumps(pairs).encode()).hexdigest()!=r["seed_commitment"]:
        raise ValueError("seed commitment mismatch")
    selected = [x for x in r["results"] if x["axis"] in AXES[:19]]
    estimate = None
    if selected and all(x["status"]=="tested" for x in selected):
        estimate = interval([1000*np.mean([x["quality"] for x in selected if x["index"]==i])
                             for i in range(c["seeds"])])
    if r["partial_predictive_index"]!=estimate:
        raise ValueError("incorrect predictive index")
    with TemporaryDirectory() as tmp:
        check = Path(tmp)/"expected"
        write(r,check)
        for f in ("runs.csv","observations.csv","index.html"):
            if (check/f).read_bytes()!=(root/f).read_bytes():
                raise ValueError("inconsistent derived report")
    return dict(checked_cells=len(expected),recomputed=tested,official=False)

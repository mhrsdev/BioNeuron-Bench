"""Public summary presentation of the KAR receipts."""
import csv
import math
import numpy as np


def write(root,rows,result):
    panels = [
        ("Recall vs learned facts","base facts","accuracy",lambda r:(r["n"],r["accuracy"]["A"])),
        ("Retention vs time","cumulative learning s","accuracy",lambda r:(r["cumulative_s"],r["accuracy"]["I"])),
        ("Forgetting vs new knowledge","facts since anchor","pp",lambda r:(r["n"]-30,
            100*(r["initial"]["accuracy"]-r["accuracy"]["I"]))),
        ("Learning speed vs size","base facts","presentations/s",
            lambda r:(r["n"],(r["new"]+20)/r["train_s"])),
        ("Memory vs capacity","state bytes","estimated facts",lambda r:(r["state_bytes"],r["recoverable"])),
        ("Reasoning vs depth","operands","accuracy",None),
        ("Energy vs learning performance","joules","accuracy",None)]
    models = list(result["results"])
    colors = ["#424242","#765186","#027263","#b04f00","#044b9e","#a5144e"]
    legend = " · ".join(f'<span style="color:{c}">{m}</span>' for m,c in zip(models,colors))
    html = ["""<!doctype html><html lang=en><meta charset=utf-8>
<title>KAR development report</title><style>body{font:16px system-ui;color:#223942;max-width:62rem;margin:3rem auto}
td,th{padding:.5rem 1rem;border-bottom:1px solid #ddd}svg{width:95%;max-width:55rem}text{font-size:13px}</style>
<h1>Knowledge acquisition and retention</h1><p>Development signals · No official score.
Uniform chance is 50%. The circuit knows the grammar. External memory is a separate control.
Per-cell clipping inflates chance results. Curves average five worlds. Overlapping points may hide each other.</p>
<p><a href="runs.jsonl">Detailed measurements</a> · <a href="summary.json">Seed summaries</a>
 · <a href="series.csv">Chart data</a></p>"""]
    html.append("<p>"+("All stages" if result["complete"] else "Partial stages")+"</p>")
    html.append("<table><tr><th>Control</th><th>Draft index</th><th>SD</th><th>95% interval</th></tr>")
    for m,r in result["results"].items():
        html.append(f"<tr><th>{m}</th><td>{r['mean']:.1f}</td><td>{r['sd']:.1f}</td>"
                    f"<td>{r['low']:.1f}–{r['high']:.1f}</td></tr>")
    html.append("</table>")
    with (root/"series.csv").open("w",encoding="utf8",newline="") as fp:
        out = csv.writer(fp)
        out.writerow(["chart","model","x_unit","y_unit","x","y"])
        for i,(title,xaxis,yaxis,fun) in enumerate(panels):
            html.append(f"<h2>{title}</h2>")
            if i==6:
                html.append("<p>Unavailable. No energy meter attached. No zero values assumed.</p>")
                continue
            groups = {}
            for m in models:
                match = [r for r in rows if r["mode"]==m]
                if i==5:
                    groups[m] = [(d,np.mean([r["reasoning"][str(d)][k]["accuracy"]
                                  for k in "CDEF" for r in match])) for d in (2,3,4)]
                else:
                    groups[m] = [np.mean([fun(r) for r in match if r["n"]==n],axis=0)
                                 for n in sorted({r["n"] for r in match})]
                for x,y in groups[m]:
                    out.writerow([title,m,xaxis,yaxis,x,y])
            allx,ally = zip(*(pt for pts in groups.values() for pt in pts))
            lo,hi = min(allx),max(allx)
            bottom,top = min(0,min(ally)),max(1,max(ally))
            def point(x,y):
                a = 96+605*(math.log10(x)-math.log10(lo))/(math.log10(hi)-math.log10(lo) or 1)
                b = 213-190*(y-bottom)/(top-bottom)
                return round(a,2),round(b,2)
            html.append(f"""<p>{legend}</p><svg viewBox="0 0 790 268" role="img" aria-label="{title}">
<path d="M96 20V213H701" stroke="#506672" fill="none"/>
<text x="4" y="15">{yaxis}</text><text x="8" y="34">{top:.4g}</text>
<text x="8" y="212">{bottom:.4g}</text><text x="96" y="236">{lo:.3g}</text>
<text x="675" y="236">{hi:.3g}</text><text x="280" y="254">{xaxis} (log scale)</text>""")
            for m,c in zip(models,colors):
                points = " ".join("%s,%s"%point(x,y) for x,y in groups[m])
                html.append(f'<polyline points="{points}" fill="none" stroke="{c}" stroke-width="2"/>')
                for x,y in groups[m]:
                    a,b = point(x,y)
                    html.append(f'<circle cx="{a}" cy="{b}" r="3" fill="{c}"><title>'
                                f'{m} · {x:.6g}, {y:.6g}</title></circle>')
            html.append("</svg>")
    html.append("</html>")
    (root/"index.html").write_text("\n".join(html),encoding="utf8")

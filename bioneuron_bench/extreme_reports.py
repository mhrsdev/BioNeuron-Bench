"""X1 portable local output. No scripts and no remote resources."""
import csv
from hashlib import sha256
from html import escape
import json
import re
from statistics import fmean


def export(report,folder):
    rows = report["rows"]
    if any(not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,60}",m) for m in report["models"]):
        raise ValueError("simple ASCII model ids required")
    fields = ("model","world","track","level","first_tick","events","updates","scored",
              "accuracy","pooled","signed","wall_s","events_s","input_sha256","predictions_sha256")
    with (folder/"summary.csv").open("x",encoding="utf8",newline="") as file:
        writer = csv.DictWriter(file,fields,extrasaction="ignore",lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    note = ("Development diagnostics only. Uniform chance 25%. Mean accuracy gives direct and "
            "recall equal weight within Grand. Intervals resample five worlds. No official BNS. "
            "Timings include host logging. Adapter counters are cumulative since reset and unverified.")
    header = ["Model","Exercise","Accuracy %","Signed %","95% interval","Events","Feedback","Wall s"]
    grid = []
    charts = []
    from .signed_metrics import whole_world
    for model in report["models"]:
        for track in report["tracks"]:
            cells = [r for r in rows if r["model"]==model and r["track"]==track]
            interval = whole_world([100*fmean(r["signed"] for r in cells if r["world"]==i)
                                    for i in range(5)])
            grid.append([model,track,f"{100*fmean(r['accuracy'] for r in cells):.2f}",
                         f"{interval['mean']:.2f}",f"{interval['low']:.2f} to {interval['high']:.2f}",
                         str(sum(r["events"] for r in cells)),str(sum(r["updates"] for r in cells)),
                         f"{sum(r['wall_s'] for r in cells):.2f}"])
            points = [100*fmean(r["accuracy"] for r in cells if r["level"]==l) for l in range(1,13)]
            path = " ".join(f"{12+i*24},{111-v:.2f}" for i,v in enumerate(points))
            charts.append(f'<section><strong>{escape(model)} / {track}</strong>'
                          '<svg viewBox="0 0 288 126" role="img" aria-label="Accuracy by level">'
                          '<path d="M12 86H276" stroke="gray" stroke-dasharray="3"/>'
                          f'<polyline points="{path}" stroke="#15655b" stroke-width="2" fill="none"/>'
                          '</svg><small>'+" · ".join(f"{v:.1f}" for v in points)+"</small></section>")
    title = "X1a / "+report["feedback"]+" feedback"
    md = ["# "+title,"",note,""]+["| "+" | ".join(line)+" |" for line in [header,["---"]*8,*grid]]
    (folder/"REPORT.md").write_text("\n".join(md)+"\n",encoding="utf8",newline="\n")
    html = ('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            '<title>'+title+'</title><style>body{max-width:1080px;margin:auto;padding:3%;font:16px/1.5 system-ui;color:#183445}'
            'div{overflow:auto}table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:.45em;border-bottom:1px solid #ddd}'
            'article{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:1em}'
            'section{background:#f3f7f9;padding:1em}svg{width:100%}</style><h1>'+title+'</h1><p>'+note+'</p><div><table>')
    for row in [header,*grid]:
        tag = "th" if row is header else "td"
        html += "<tr>"+"".join(f"<{tag}>{escape(v)}</{tag}>" for v in row)+"</tr>"
    html += ('</table></div><h2>Accuracy by level</h2><p>Levels 1–12, percent. Dashed line at chance.</p>'
             '<article>'+"".join(charts)+'</article>')
    (folder/"index.html").write_text(html,encoding="utf8",newline="\n")
    report["files"] = {name:sha256((folder/name).read_bytes()).hexdigest()
                       for name in ("events.jsonl","summary.csv","index.html","REPORT.md")}
    (folder/"report.json").write_text(json.dumps(report,allow_nan=False),encoding="utf8",newline="\n")

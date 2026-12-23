"""Static D2 report. No scripts or participant-supplied markup."""
import csv
from html import escape
from pathlib import Path

from .bns13 import canonical
from .nec_world import STAGES


def fmt(n):
    return "Unavailable" if n is None else f"{n:,.5f}"


def ci(d):
    return f"{d['mean']:.5f} [{d['low']:.5f}, {d['high']:.5f}]"


def export(result, out):
    out = Path(out)
    md, html = [], [
        '<!doctype html><html lang="en"><meta charset="utf-8"><title>D2 diagnostic</title>',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<style>body{font:16px/1.5 system-ui;color:#163c39;margin:4% auto;padding:1rem;'
        'max-width:75rem}section{overflow:auto}table{border-collapse:collapse;'
        'font-variant-numeric:tabular-nums}th,td{padding:.5rem;border:1px solid #bdcdc9;'
        'text-align:right}th{background:#dfefed}td:first-child{text-align:left}</style><body>']

    def para(text, tag="p"):
        md.extend([dict(h1="# ", h2="## ").get(tag,"")+text, ""])
        html.append(f"<{tag}>{escape(text)}</{tag}>")

    def table(header, rows):
        md.extend(["| " + " | ".join(header) + " |", "|"+"---|"*len(header)])
        html.append("<section><table><thead><tr>" +
                    "".join(f'<th scope="col">{escape(s)}</th>' for s in header)
                    + "</tr></thead><tbody>")
        for row in rows:
            cells = list(map(str,row))
            md.append("| "+" | ".join(cells)+" |")
            html.append("<tr>"+"".join(f"<td>{escape(s)}</td>" for s in cells)+"</tr>")
        md.append("")
        html.append("</tbody></table></section>")

    para("BNS13-D2 · Experimental diagnostic", "h1")
    para("Unapproved parallel arithmetic. Official BNS unavailable. No rankings.")
    para("Combined draft candidate = "+fmt(result["candidate"])+
         ". Uncapped = "+fmt(result["uncapped"])+". Cap = "+fmt(result["cap"])+".")
    if result["blockers"]:
        para("Blocking evidence gaps include "+", ".join(result["blockers"])+".")
    if result["categories"]:
        table(["Category","Weight","Signed","Points"],(
            [k,v["weight"],fmt(v["signed"]),fmt(v["points"])]
            for k,v in result["categories"].items()))
        table(["Domain","Per 1,000"],([k,fmt(v["per_1000"])]
                                     for k,v in result["domains"].items()))
    para("Continuous evidence", "h2")
    rows = []
    if result["nec"] is not None:
        data = result["nec"]
        para("A is primary. B adds rest, C adds gain and D adds both. S discards its "
             "rest update. Z always answers zero and R rejects all. Only A can enter "
             "Grand. Intervals resample 20 worlds. Energy and GPU usage unavailable.")
        table(["Arm","Signed [95%]","Stage 5 minus 4 recall","Final minus initial"],(
            [arm,ci(record["signed"]),ci(record["recovery"]),ci(record["initial_to_final"])]
            for arm,record in data["arms"].items()))
        para("Paired signed effects", "h2")
        table(["Contrast","Mean [95%]"],([k,ci(v)] for k,v in data["contrasts"].items()))
        para("Primary stage means", "h2")
        table(["Stage","Raw","Balanced","Coverage","Detection","Brier","Signed","Last recall",
               "Ops","Managed ms"],(
            [STAGES[j],*[fmt(r[k]) for k in ("accuracy","balanced","coverage","detection",
             "brier","signed")],fmt(r["last"]/32),fmt(r["ops"]),fmt(r["wall_ms"])]
            for j,r in enumerate(data["arms"]["A"]["stages"])))
        for arm,record in data["arms"].items():
            for item in record["stages"]:
                r = dict(arm=arm, **item)
                bounds = r.pop("signed_interval")
                rows.append(dict(**r, low=bounds["low"], high=bounds["high"]))
    else:
        para("Continuous evidence incomplete.")
    para("Synthetic arithmetic only", "h2")
    para("These sensitivity rows use hypothetical profiles, separate from all observed "
         "NEC values. The integrated endpoint equals 0.6. Other categories equal 0.7 "
         "except the indicated robustness contrast.")
    table(["Synthetic NEC","Robustness","Share","Grand signed","Uncapped","Cap","Candidate"],(
        [r["nec"], .05 if r["weak"] else .7, r["share"],fmt(r["grand_signed"]),
         fmt(r["uncapped"]),fmt(r["cap"]),fmt(r["candidate"])] for r in result["sensitivity"]))
    out.mkdir(exist_ok=True, parents=True)
    with (out/"stages.csv").open("x", encoding="utf8", newline="") as stream:
        writer = csv.DictWriter(stream,fieldnames=list(rows[0]) if rows else ["arm","stage"],
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    for name, payload in (("summary.json",canonical(result)+b"\n"),
                          ("report.md","\n".join(md).encode()),
                          ("index.html",("\n".join(html)+"\n</body></html>\n").encode())):
        with (out/name).open("xb") as file:
            file.write(payload)

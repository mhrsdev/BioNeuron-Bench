"""Candidate report formats, including incomplete rows."""
import json
from .extreme_bns import DOMAINS,number,require

def export_arithmetic(result,folder):
    """Render a validated result, including a human-readable incomplete status."""
    import csv
    from pathlib import Path
    folder = Path(folder)
    folder.mkdir(exist_ok=False,parents=True)
    if result.get("official") is not False or result["bns"] is not None:
        raise ValueError("no official score")
    if result["status"] not in {"invalid","arithmetic_only","unsupported"}:
        raise ValueError("invalid status")
    label = "X1a arithmetic only. No official score. Status "+result["status"]
    with (folder/"arithmetic.json").open("x",encoding="utf8") as f:
        json.dump(result,f,allow_nan=False)
    with (folder/"levels.csv").open("x",encoding="utf8",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["status","domain","test","level","signed","domain_per_1000","candidate","official"])
        for d,items in result.get("test_levels",{}).items():
            for t,levels in items.items():
                require(t in DOMAINS[d])
                for l,v in enumerate(levels,1):
                    writer.writerow([result["status"],d,t,l,number(v),number(result["per_1000"][d]),
                                     number(result["candidate"]),False])
        if result["candidate"] is None:
            writer.writerow([result["status"],None,None,None,None,None,None,False])
    lines = [label,""]
    if result["candidate"] is not None:
        lines += [f"Candidate BNS {number(result['candidate']):.6f} / 100000",
                  "Descriptive paired interval "+" to ".join(f"{number(v):.6f}" for v in result["candidate_interval"])]
        for d in DOMAINS:
            lines.append(f"{d} {number(result['per_1000'][d]):.6f} / 1000")
    else:
        lines.append("Candidate unavailable")
    view = "\n\n".join(lines)+"\n"
    (folder/"README.md").write_text(view,encoding="utf8")
    (folder/"index.html").write_text('<!doctype html><meta charset="utf-8"><title>X1a</title><pre>'+
                                     view+'</pre>',encoding="utf8")

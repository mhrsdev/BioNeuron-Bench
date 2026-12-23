"""Export and validate BNS13-D1 development results. Never issues official scores."""
import argparse
import csv
from html import escape
from io import StringIO
import json
from pathlib import Path

from .bns13 import calculate,canonical,loads,must,reference,digest

PIN = "4ca953ec91accd825fe265103a61b7efd4a48eeeed7f593230f35f77cc2de427"


def fixed():
    ref = reference()
    must(digest(ref)==PIN,"reference digest mismatch")
    return ref


def summary(result):
    def fmt(v):
        return "N/A" if v is None else f"{v:.4f}"
    lines = [
        ("SYNTHETIC FIXTURE ONLY. No measured model results."
         if result["metadata"]["profile"]["track"]=="synthetic controls" else "BNS13-D1 research calculation"),
        "Official score unavailable. No eligibility or authentication.",
        " | ".join(f"{key} {fmt(result[key])}" for key in ("uncapped","cap","candidate")),
        "Reason "+result["reason"],
        "Candidate interval "+str(result["interval"]),
        "Limiting categories "+(", ".join(result["limiting"]) or "none"),
        "Blockers "+(", ".join(result["blockers"]) or "none"),
        "Missing cells "+str(len(result["missing"])),
        "",
        "Category                   Tested / expected     Points / budget",
    ]
    for name,row in result["categories"].items():
        lines.append(f"{name:26} {row['tested']:4} / {row['required']:4}      "
                     f"{fmt(row['points']):>12} / {row['weight']:5}")
    lines.append("")
    for name,data in result["domains"].items():
        lines.append(f"{name:26} {fmt(data['per_1000'] if data else None)} / 1000")
    for name,data in result["classes"].items():
        lines.append(f"{name:26} {fmt(data['candidate'] if data else None)} / 100000")
    return "\n".join(lines)


def render(submission,precommit,review):
    fixed()
    result = calculate(submission,precommit,review)
    text = json.dumps(result,ensure_ascii=True,sort_keys=True,allow_nan=False,indent=2)
    title = summary(result)
    output = StringIO(newline="")
    writer = csv.writer(output,lineterminator="\n")
    writer.writerow(("section","entry","value_json"))
    # Keep dynamic inputs in JSON objects to avoid interpreting formula-like strings.
    for key,value in result.items():
        if isinstance(value,dict):
            for name,v in sorted(value.items()):
                writer.writerow((key,name,canonical({"value":v}).decode()))
        else:
            writer.writerow((key,"all",canonical({"value":value}).decode()))
    for index,row in enumerate(submission["rows"]):
        writer.writerow(("evidence",index,canonical(row).decode()))
    html = ('<!doctype html><meta charset="utf-8"><title>BNS13-D1 arithmetic</title>'
            '<style>body{max-width:72rem;margin:auto;padding:2rem;color:#18354a}'
            'pre{overflow:auto;line-height:1.5;background:#f0f6fa;padding:1rem}</style>'
            '<h1>Development report</h1><pre>'+escape(title)+'</pre>'
            '<details><summary>Metadata, coverage, levels and intervals</summary>'
            '<pre>'+escape(text)+'</pre></details>')
    markdown = "# Development report\n\n"+'\n'.join(('    '+line).rstrip() for line in title.splitlines())
    markdown += "\n\n## Metadata, coverage, levels and intervals\n\n"
    markdown += "\n".join("    "+line for line in text.splitlines())+"\n"
    return {"result.json":text+"\n","result.csv":output.getvalue(),"result.md":markdown,
            "index.html":html+"\n","submission.json":canonical(submission).decode()+"\n"}


def export(submission,precommit,review,out):
    data = render(submission,precommit,review)
    folder = Path(out)
    folder.mkdir(parents=True,exist_ok=False)
    for name,content in data.items():
        (folder/name).write_bytes(content.encode("utf8"))


def read(path):
    path = Path(path)
    must(not path.is_symlink() and path.is_file() and path.stat().st_size<=16*1024*1024)
    return loads(path.read_bytes())


def verify(folder,precommit,review):
    root = Path(folder)
    must(not root.is_symlink())
    data = render(read(root/"submission.json"),precommit,review)
    for name,content in data.items():
        path = root/name
        expected = content.encode("utf8")
        must(not path.is_symlink() and path.is_file() and path.stat().st_size==len(expected)
             and path.read_bytes()==expected,"result mismatch")
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action",choices=("reference","fixture","verify","export"))
    parser.add_argument("out",type=Path)
    parser.add_argument("--submission",type=Path)
    parser.add_argument("--precommit",type=Path)
    parser.add_argument("--review",type=Path)
    args = parser.parse_args()
    if args.action=="reference":
        with args.out.open("xb") as f:
            f.write(canonical(fixed()))
    elif args.action=="fixture":
        from .bns13_fixture import fixture,sensitivity
        submitted,plan,review = fixture()
        export(submitted,plan,review,args.out)
        for name,value in (("precommit",plan),("review",review),("sensitivity",sensitivity())):
            (args.out/(name+".json")).write_bytes(canonical(value))
    else:
        if not args.precommit or not args.review:
            parser.error("external precommit and review required")
        plan,review = read(args.precommit),read(args.review)
        if args.action=="export":
            if not args.submission:
                parser.error("submission required")
            export(read(args.submission),plan,review,args.out)
        else:
            verify(args.out,plan,review)
            print("Exact arithmetic export replay passed. No official eligibility.")


if __name__=="__main__":
    main()

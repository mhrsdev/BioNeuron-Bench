"""Command line interface. Only built-in public models are selectable."""
import argparse
import json
from pathlib import Path

from .baselines import REGISTRY
from .engine import env, run
from .tasks import AXES, LEVELS


def main(argv=None):
    cli = argparse.ArgumentParser(prog="bioneuron-bench")
    cli.add_argument("--version", action="version", version="%(prog)s 1.1.0")
    commands = cli.add_subparsers(dest="command",required=True)
    commands.add_parser("evaluate",help="Run integrated reference tracks including NEC").add_argument("--out",type=Path,required=True)
    commands.add_parser("replay",help="Verify an integrated reference run").add_argument("directory",type=Path)
    score = commands.add_parser("score",help="Provisional D2 for a reviewed RG1 packet")
    for name in ("bundle","trust","out"):
        score.add_argument("--"+name,type=Path,required=True)
    score.add_argument("--pin",required=True)
    for name in ("allen-export","allen-score"):
        sub = commands.add_parser(name,help="Local current-clamp NWB "+name.split("-")[1])
        for option in ("nwb","manifest","out"):
            sub.add_argument("--"+option,type=Path,required=True)
        if name=="allen-score":
            sub.add_argument("--prediction",type=Path,required=True)
    commands.add_parser("list")
    commands.add_parser("env")
    commands.add_parser("verify").add_argument("directory")
    exercise = commands.add_parser("run",help="Historical seven-level diagnostic")
    exercise.add_argument("--model",choices=sorted(REGISTRY),required=True)
    exercise.add_argument("--axes",help="comma-separated axes")
    exercise.add_argument("--levels",help="comma-separated levels 1–7")
    exercise.add_argument("--seeds",type=int,default=5)
    exercise.add_argument("--out",required=True)
    exercise.add_argument("--no-feedback",action="store_true")
    args = cli.parse_args(argv)
    if args.command in ("allen-export","allen-score"):
        from . import allen
        try:
            if args.command=="allen-export":
                result = allen.commands(args.nwb,args.manifest,args.out)
            else:
                result = allen.compare(args.nwb,args.manifest,args.prediction,args.out)
        except Exception as exc:
            cli.error(f"Check the measured extra, paired sweeps and fresh output ({type(exc).__name__})")
        print(json.dumps(result,allow_nan=False))
        return 0
    if args.command in ("evaluate","replay","score"):
        from . import stable
        try:
            if args.command=="evaluate":
                data = stable.evaluate(args.out)
            elif args.command=="replay":
                data = stable.verify(args.directory)
            else:
                data = stable.score(args.bundle,args.trust,args.pin,args.out)
        except Exception as exc:
            cli.error(f"Invalid or incomplete evidence or unavailable path ({type(exc).__name__})")
        print(json.dumps({k:data[k] for k in ("software","provisional","maximum","nec_signed","official","blockers")}))
        return 0
    if args.command=="list":
        print(json.dumps(dict(models=list(REGISTRY),axes=AXES,levels=LEVELS),indent=2))
    elif args.command=="env":
        print(json.dumps(env(),indent=2))
    elif args.command=="verify":
        from .reports import verify
        print(json.dumps(verify(args.directory),indent=2))
    else:
        axes = None if args.axes is None else args.axes.split(",")
        levels = None if args.levels is None else list(map(int,args.levels.split(",")))
        result = run(REGISTRY[args.model],axes=axes,levels=levels,name=args.model,
                     feedback=not args.no_feedback,seeds=args.seeds,out=args.out)
        counts = {s:sum(r["status"]==s for r in result["results"])
                  for s in ("tested","unsupported","failed")}
        print(json.dumps(dict(status=result["status"],counts=counts,
                              partial=result["partial_predictive_index"]),indent=2))
        return int(counts["failed"]>0)
    return 0


if __name__=="__main__":
    raise SystemExit(main())

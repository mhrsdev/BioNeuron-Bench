"""HC1. Find local development commands. No participant code is executed."""
import argparse
from contextlib import nullcontext
import importlib.metadata as meta
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


# These are the complete argv prefixes permitted by the help checker.
# A search term may select a row, never supply a module or argument.
ROUTES = (
    ("scope", "data", "release_scope show", "show"),
    ("scope", "data", "release_scope export", "target"),
    ("scope", "data", "release_scope verify", "target --checkout"),
    ("intervention recall", "starter", "participant init", "path"),
    ("intervention recall", "reference", "participant demo", "path"),
    ("intervention recall", "data", "participant verify", "path --source"),
    ("temporal sequence", "starter", "participant streams init", "path"),
    ("temporal sequence", "reference", "participant streams demo", "path"),
    ("temporal sequence", "data", "participant streams verify", "path --source"),
    ("speech image", "starter", "participant pairs init", "path"),
    ("speech image", "reference", "participant pairs demo", "path --local --av2"),
    ("speech image", "data", "participant pairs verify", "path --local --av2 --source"),
    ("continual correction", "starter", "participant continual init", "path"),
    ("continual correction", "data", "participant continual verify", "path --source"),
    ("evidence index", "data", "participant summary pin", "bundle plan --model --version"),
    ("evidence index", "data", "participant summary build", "bundle plan out --local --av2"),
    ("evidence index", "data", "participant summary verify", "bundle plan out --local --av2"),
    ("endurance", "starter", "nec_custom init", "file"),
    ("endurance", "data", "nec_custom verify", "folder --source"),
    ("endurance repeat", "data", "nec_repeat", "left right --source --out"),
    ("endurance", "reference", "nec", "--out --standard"),
    ("dendrite", "starter", "dendritic init", "file"),
    ("dendrite", "reference", "dendritic panel", "--external --out"),
    ("resource switch", "starter", "resource_switch init", "file"),
    ("visual report", "mixed", "studio", "--manual --input --run-extreme --out"),
)


def check(route, required, cwd):
    cmd = [sys.executable, "-I", "-B", "-X", "utf8", "-m", *("bioneuron_bench." + route).split(), "--help"]
    env = dict(os.environ, COLUMNS="120")
    result = subprocess.run(cmd, cwd=cwd, env=env, timeout=15, capture_output=True)
    words = set(re.findall(rb"--?[a-z][a-z0-9-]*|[a-z][a-z0-9_]*", result.stdout.lower()))
    missing = sorted({w.encode() for w in required.split()} - words)
    if result.returncode or b"--help" not in words or missing:
        raise RuntimeError(f"check {route} failed, exit {result.returncode}, missing {missing}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("search", nargs="?", default="", help="literal topic or command substring")
    p.add_argument("--mode", choices=sorted({r[1] for r in ROUTES}))
    p.add_argument("--check", action="store_true", help="ask installed modules for help only")
    args = p.parse_args()
    rows = [(topic, mode, route, required) for topic, mode, route, required in ROUTES
            if (not args.mode or args.mode == mode)
            and args.search.casefold() in (topic + " " + route).casefold()]
    if not rows:
        p.error("no matching route")
    if args.check:
        if not sys.flags.isolated or sys.prefix == sys.base_prefix:
            p.error("use python -I inside the trusted development virtual environment")
        if meta.version("bioneuron-bench") != "1.0.0rc1+necd1":
            p.error("expected the development wheel, see docs/PARTICIPANT_COMMANDS.md")
    print("Development only. Mode describes use after help. Data commands may write reports.")
    with tempfile.TemporaryDirectory() if args.check else nullcontext() as folder:
        for topic, mode, route, required in rows:
            print(f"{topic:<21} {mode:<10} python -I -B -m bioneuron_bench.{route} --help")
            if args.check:
                check(route, required, Path(folder))
    print(len(rows), "help checks passed" if args.check else "routes listed")


if __name__ == "__main__":
    main()

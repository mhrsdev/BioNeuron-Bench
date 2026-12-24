"""POS2 offline CX7 scope preflight. Inspect pinned local bytes, never run a candidate."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import re
import stat
import sys
import sysconfig
from zipfile import BadZipFile, ZipFile

MIB = 1 << 20
LOCK = "schemas/release-scope.json"


def require(valid, reason):
    if not valid:
        raise ValueError(reason)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def sha(raw):
    return sha256(raw).hexdigest()


def mapping(raw):
    def unique(items):
        out = dict(items)
        require(len(items) == len(out), "duplicate key")
        return out
    obj = json.loads(raw.decode("utf8"), object_pairs_hook=unique)
    require(type(obj) is dict and raw == canonical(obj) + b"\n", "canonical record required")
    return obj


def local(path):
    p = Path(os.path.abspath(path))
    for part in (p, *p.parents):
        info = part.lstat()
        require(not stat.S_ISLNK(info.st_mode) and
                not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
                "linked path")
    return p


def read(path, limit):
    p = local(path)
    info = p.lstat()
    require(stat.S_ISREG(info.st_mode) and 0 < info.st_size <= limit, "file limits")
    with p.open("rb") as fd:
        require(os.path.samestat(info, os.fstat(fd.fileno())), "unstable file")
        data = fd.read(limit + 1)
    require(len(data) == info.st_size, "file changed")
    return data


def pinned_plan(raw, expect):
    plan = mapping(raw)
    require(sha(canonical(plan)) == expect, "plan pin")
    require(set(plan) == {"format", "model", "version", "common_source", "scope", "tracks",
                          "mode", "eligible", "official"} and plan["format"] == "CX7-v1" and
            type(plan["tracks"]) is dict and 1 <= len(plan["tracks"]) <= 5 and
            set(plan["tracks"]) <= {"cx2", "cx4", "cx5", "cx6", "cx8"} and
            plan["eligible"] is False and plan["official"] is False and
            re.fullmatch("[0-9a-f]{64}", plan["scope"]), "scope header")
    return plan


def payload(raw, wheel_sha):
    require(sha(raw) == wheel_sha, "wheel pin")
    members = {}
    with ZipFile(BytesIO(raw)) as wheel:
        entries = wheel.infolist()
        require(1 <= len(entries) <= 512 and sum(z.file_size for z in entries) <= 32*MIB,
                "archive limit")
        seen = set()
        for z in entries:
            name = z.filename
            require(z.orig_filename == name and name.casefold() not in seen and
                    re.fullmatch("[a-zA-Z0-9_.+/=-]+", name) and
                    not {"", ".", ".."}.intersection(name.split("/")) and
                    not stat.S_ISLNK(z.external_attr >> 16) and not z.flag_bits & 1 and
                    0 <= z.file_size <= 4*MIB, "unexpected member")
            seen.add(name.casefold())
            if not name.startswith("bioneuron_bench/"):
                require(".dist-info/" in name, "unexpected distribution")
                continue
            key = name.split("/", 1)[1]
            require(key == LOCK or re.fullmatch(r"[a-zA-Z0-9_]+\.py|schemas/[a-zA-Z0-9_.-]+\.schema\.json",
                                                 key), "unknown package member")
            members[key] = wheel.read(z)
    require({LOCK, "__init__.py", "participant_summary.py", "release_scope.py"} <= members.keys(),
            "missing evaluator")
    lock = mapping(members[LOCK])
    sources = {k: sha(v.replace(b"\r\n", b"\n")) for k, v in members.items() if k != LOCK}
    require(lock["version"] == "SC1" and lock["package"] == sources, "source mismatch")
    return members, sha(canonical(lock))


def installed(root, members):
    package = local(root)
    actual = set()
    for folder in (package, local(package/"schemas")):
        for entry in folder.iterdir():
            p = local(entry)
            if p.name == "__pycache__" and p.is_dir():
                continue
            if p == package/"schemas" and p.is_dir():
                continue
            key = p.relative_to(package).as_posix()
            require(key in members and read(p, 4*MIB) == members[key], "installed source mismatch")
            actual.add(key)
    require(actual == set(members), "incomplete installation")


def preflight(plan, expect, wheel, wheel_sha, check_installed=False):
    wanted = pinned_plan(read(plan, 65536), expect)
    members, fingerprint = payload(read(wheel, 16*MIB), wheel_sha)
    require(wanted["scope"] == fingerprint, "different evaluator scope")
    require("cx8" not in wanted["tracks"] or "participant_continual.py" in members,
            "missing continual support")
    if check_installed:
        require(sys.prefix != sys.base_prefix, "isolated environment required")
        root = local(sysconfig.get_path("purelib"))
        require(root.is_relative_to(local(sys.prefix)), "outside environment")
        installed(root / "bioneuron_bench", members)
    return dict(status="scope_match", tracks=sorted(wanted["tracks"]), members=len(members),
                scope=fingerprint, installed_checked=check_installed, wheel_sha256=wheel_sha,
                plan_digest=expect, evidence_verified=False, eligible=False, score=None)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("plan", type=Path)
    cli.add_argument("--expect", required=True, help="retained CX7 canonical content digest")
    cli.add_argument("--wheel", type=Path, required=True)
    cli.add_argument("--wheel-sha", required=True, help="independent trusted wheel SHA-256")
    cli.add_argument("--installed", action="store_true")
    args = cli.parse_args()
    if not sys.flags.isolated:
        cli.error("use python -I -B")
    try:
        print(json.dumps(preflight(args.plan, args.expect, args.wheel, args.wheel_sha, args.installed)))
    except (OSError, ValueError, KeyError, TypeError, BadZipFile, RuntimeError, OverflowError,
            RecursionError, EOFError, NotImplementedError):
        print(json.dumps(dict(status="rejected", eligible=False, score=None)))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

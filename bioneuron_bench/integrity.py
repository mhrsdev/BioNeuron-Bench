"""Development post-run verifier. Expected receipts come from an external witness."""
from hashlib import sha256
from secrets import compare_digest, token_bytes
import json
import re

FREEZE = set("protocol scorer environment dataset model configuration disclosures isolation budget".split())
RECEIPT = set("world case prediction feedback resources log previous status".split())
TERMINAL = ("completed","failed","timeout","unsupported","interrupted")
PREFIX = b"BioNeuron-Bench/witness/development/1\x00"


def require(condition):
    if not condition:
        raise ValueError("invalid witness evidence")


def valid(x):
    return type(x) is str and re.fullmatch("[a-f0-9]{64}",x) is not None


def encode(obj):
    return json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(",",":"),
                      allow_nan=False).encode("ascii")


def freeze(manifest):
    require(type(manifest) is dict and set(manifest)==FREEZE|{"revision","cases"})
    require(all(valid(manifest[k]) for k in FREEZE))
    require(type(manifest["revision"]) is str and re.fullmatch("[0-9a-f]{40}",manifest["revision"]))
    cases = manifest["cases"]
    require(type(cases) is list and 5<=len(cases)<=100000)
    require(all(valid(h) for h in cases) and len(set(cases))==len(cases))
    return sha256(PREFIX+b"freeze"+encode(manifest)).hexdigest()


def material():
    """Judge only. Never pass this to the adapter or record it in logs."""
    return token_bytes(32),token_bytes(32)


def commitment(frozen,seed,nonce):
    require(valid(frozen) and all(type(k) is bytes and len(k)==32 for k in (seed,nonce)))
    require(seed!=nonce and any(seed) and any(nonce))
    return sha256(PREFIX+b"draw"+bytes.fromhex(frozen)+seed+nonce).hexdigest()


def entry(row):
    require(type(row) is dict and set(row)==RECEIPT)
    require(row["status"] in TERMINAL and all(valid(row[k]) for k in RECEIPT-{"status"}))
    return sha256(PREFIX+b"event"+encode(row)).hexdigest()


def verify(manifest,openings,records,*,frozen,commitments,tip):
    """Check chronological receipts after closing a development panel.

    frozen, commitments and tip must be independent public witness statements.
    Never use live official seed material in this development implementation.
    """
    require(valid(frozen) and valid(tip) and compare_digest(freeze(manifest),frozen))
    require(type(commitments) is list and type(openings) is list and type(records) is list)
    require(len(commitments)==len(openings)==len(records)==len(manifest["cases"]))
    used,logs,bad = set(),set(),[]
    parent = initial(frozen,commitments)
    for case,draw,reveal,row in zip(manifest["cases"],commitments,openings,records):
        require(type(reveal) in (tuple,list) and len(reveal)==2 and valid(draw))
        require(compare_digest(commitment(frozen,*reveal),draw))
        require(all(x not in used for x in reveal))
        used.update(reveal)
        digest = entry(row)
        require(row["world"]==draw and row["case"]==case and row["previous"]==parent)
        require(row["log"] not in logs)
        logs.add(row["log"])
        if row["status"]!="completed":
            bad.append(case)
        parent = digest
    require(compare_digest(parent,tip))
    return {"official":False,"bns":None,"covered":len(records),"incomplete":bad,"tip":tip}


def initial(frozen,commitments):
    require(valid(frozen) and type(commitments) is list and all(valid(v) for v in commitments))
    return sha256(PREFIX+b"schedule"+bytes.fromhex(frozen)+encode(commitments)).hexdigest()

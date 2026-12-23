"""Judge-owned score process. Only Python standard library, only bounded data."""
import hashlib
import json
import sys


def canonical(obj):
    return (json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"),
                       allow_nan=False) + "\n").encode("ascii")


def fields(raw, expected, cap):
    if not 0 < len(raw) <= cap:
        raise ValueError("invalid record size")
    obj=json.loads(raw.decode("ascii"))
    if type(obj) is not dict or set(obj)!=set(expected) or canonical(obj)!=raw:
        raise ValueError("invalid field set or encoding")
    return obj


def bit(n):
    if type(n)!=int or n not in (0,1):
        raise ValueError("expected a binary integer")
    return n


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def score(request):
    msg=fields(request, ("truth","predictions","frozen","receipt"), 1<<20)
    if not all(type(msg[k]) is list for k in msg):
        raise ValueError("invalid ledger")
    truth,pred=msg["truth"],msg["predictions"]
    if len(truth)!=len(pred) or not 16<=len(truth)<=4096:
        raise ValueError("incomplete trial")
    for key,values in (("frozen",truth),("receipt",pred)):
        if msg[key] != [len(values),digest(values)] or type(msg[key][0]) is not int:
            raise ValueError("unverified commitment")
    matrix=[[0,0],[0,0]]
    for y,p in zip(truth,pred):
        matrix[bit(y)][bit(p)]+=1
    if min(map(sum,matrix))==0:
        raise ValueError("missing class")
    balanced=sum(row[i]/sum(row) for i,row in enumerate(matrix))/2
    return {"n":len(pred),"matrix":matrix,"balanced_accuracy":balanced,
            "prediction_digest":digest(pred),"official":False}


if __name__=="__main__":
    try:
        result=score(sys.stdin.buffer.read((1<<20)+1))
        sys.stdout.buffer.write(canonical(result))
    except Exception:
        raise SystemExit("score rejected")

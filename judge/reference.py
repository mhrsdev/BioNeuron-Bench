"""Reviewed threshold fixture with no judge dependencies."""
import json
import sys


def answer(raw):
    msg=json.loads(raw.decode("ascii"))
    if type(msg) is not dict or set(msg)!={"x"}:
        raise ValueError("unexpected fields")
    x=msg["x"]
    if type(x)!=list or len(x)!=8 or not all(type(n)==int and -100<=n<=100 for n in x):
        raise ValueError("invalid coordinates")
    return b'{"prediction":1}\n' if x[0]>0 else b'{"prediction":0}\n'


if __name__=="__main__":
    for line in iter(lambda: sys.stdin.buffer.readline(128),b""):
        sys.stdout.buffer.write(answer(line))
        sys.stdout.buffer.flush()

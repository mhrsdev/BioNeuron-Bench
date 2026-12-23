"""Only reviewed alpha Centroid, isolated from the generator and scorer."""
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from baselines import Centroid


def dispatch(model,last,msg):
    if type(msg)!=dict or len(msg)!=1:
        raise ValueError
    if msg.get("reset") is True:
        model.reset(0,16,2)
        return None,{"ok":1}
    if "x" in msg:
        x=msg["x"]
        if (type(x)!=list or len(x)!=16 or
                not all(type(v) is float and -1<=v<=1 for v in x)):
            raise ValueError
        sample=np.array(x)
        sample.flags.writeable=False
        return sample,{"prediction":model.predict(sample)}
    if last is not None and type(msg.get("teach")) is int and msg["teach"] in (0,1):
        model.learn(last,msg["teach"])
        return None,{"ok":1}
    raise ValueError


def run():
    last=None
    model=Centroid()
    for raw in iter(lambda:sys.stdin.buffer.readline(1024),b""):
        msg=json.loads(raw.decode("ascii"))
        encode=lambda obj: (json.dumps(obj,allow_nan=False,separators=(",",":"))+"\n").encode()
        if encode(msg)!=raw:
            raise ValueError
        last,out=dispatch(model,last,msg)
        sys.stdout.buffer.write(encode(out))
        sys.stdout.buffer.flush()


if __name__=="__main__":
    try:
        run()
    except Exception:
        raise SystemExit("invalid request")

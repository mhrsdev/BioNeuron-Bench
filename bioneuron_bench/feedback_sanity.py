"""Development-only feedback calibration. See docs/FEEDBACK_SANITY.md."""
from pathlib import Path
import hashlib
import json
import sys
import time
import numpy as np
from .frontier_models import REGISTRY


def experiment():
    rows = []
    for world,seed in enumerate([571,3421,7613,12457,18313]):
        rng = np.random.default_rng([84012,world])
        mapping = rng.permutation(4)
        x = np.empty((768,40),dtype=np.int16)
        y = []
        for row in x:
            k = int(rng.integers(4))
            row[:] = rng.integers(-1,2,size=40,dtype=np.int16)
            row[8+k::4] = 3
            y.append(int(mapping[k]))
        scrambled = np.random.default_rng([735,world]).integers(4,size=512)
        digest = hashlib.sha256(x.astype("<i2").tobytes()+bytes(y)).hexdigest()
        for name,make in REGISTRY.items():
            for policy in ("withheld","taught","scrambled","delayed"):
                start = time.perf_counter_ns()
                model = make()
                model.reset(seed,40,4)
                pred = []
                delay = 5 if policy=="delayed" else 0
                for t in range(768):
                    obs = x[t].copy()
                    obs.flags.writeable = False
                    p = model.predict(obs)
                    if type(p) is not int or p not in range(4):
                        raise ValueError("invalid response")
                    pred.append(p)
                    if delay<=t<512 and policy!="withheld":
                        i = t-delay
                        teacher = int(scrambled[i]) if policy=="scrambled" else y[i]
                        model.learn(i,x[i].copy(),teacher)
                elapsed = time.perf_counter_ns()-start
                cm = np.bincount(4*np.array(y[512:])+pred[512:],minlength=16).reshape(4,4)
                rows.append(dict(model=name,world=world,policy=policy,wall_ns=elapsed,
                                 matrix=cm.tolist(),accuracy=int(cm.trace())/256,
                                 predictions=hashlib.sha256(bytes(pred)).hexdigest(),
                                 inputs=digest,resources=model.resources()))
    summary = {}
    samples = np.random.default_rng(271828).integers(5,size=(10000,5))
    for name in REGISTRY:
        r = np.array([z["accuracy"] for z in rows if z["model"]==name]).reshape(5,4)
        diff = 100*(r[:,1:2]-r[:,[0,2]])
        ci = np.percentile(diff[samples].mean(1),[2.5,97.5],axis=0)
        summary[name] = dict(order=["withheld","taught","scrambled","delayed"],
                             means=r.mean(0).tolist(),delta_pp=diff.mean(0).tolist(),
                             limits_pp=ci.tolist(),positive=bool(np.all(ci[0]>0)))
    return dict(official=False,bns=None,rows=rows,summary=summary)


if __name__=="__main__":
    result = experiment()
    with Path(sys.argv[1]).open("x",encoding="utf8",newline="\n") as f:
        json.dump(result,f,allow_nan=False,indent=1)
        f.write("\n")

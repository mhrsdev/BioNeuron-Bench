"""Trace the exact sparse readout against a dense independent decoder."""
import json
from pathlib import Path
import sys
import time
import numpy as np
from bioneuron_bench.frontier_models import create


def profile(width):
    x = np.random.default_rng(1347).integers(-1,4,(32,40),dtype=np.int16)
    x.flags.writeable = False
    model = create("local_snn",width)
    model.reset(873,40,4)
    started = time.perf_counter_ns()
    observed = []
    for i,row in enumerate(x):
        observed.append(model.predict(row))
        model.learn(i,row,i%4)
    ns = time.perf_counter_ns()-started
    r = model.resources()
    volts = np.zeros(width)
    conn = np.random.default_rng(873).normal(0,.22,(width,40))
    outputs = np.zeros((4,width))
    routed = writes = count = 0
    norm = np.array([2,255,3,32,3,3,16,16]+[3]*32)
    for i,row in enumerate(x):
        volts = conn.dot(row/norm)+volts*.75
        spikes = volts>=1.
        volts[spikes] = 0.
        y = outputs.dot(spikes.astype(float))
        winner = max(range(4),key=lambda k:y[k]) if max(y)>=1 else 0
        if winner!=observed[i]:
            raise ValueError("decoder mismatch")
        active = int(np.count_nonzero(spikes))
        count += active+int(np.count_nonzero(y>=1))
        routed += 4*active
        if winner!=i%4:
            outputs[i%4] += .25*spikes
            outputs[winner] -= .25*spikes
            writes += 2*active
    for key,value in dict(hidden_units=width,dense_macs=width*40*32,
                          synapses=width*44,spikes=count,synaptic_events=routed,
                          weight_updates=writes,steps=32,feedback=32).items():
        if r[key]!=value:
            raise ValueError(key)
    if not np.array_equal(outputs,model.out) or not np.allclose(volts,model.state,rtol=0,atol=1e-12):
        raise ValueError("state mismatch")
    return dict(resources=r,decisions=observed,wall_ns=ns)


if __name__=="__main__":
    data = [profile(w) for w in (32,128,512,2048,8192,32768)]
    with Path(sys.argv[1]).open("x",encoding="utf8",newline="\n") as out:
        json.dump({"official":False,"scores":None,"rows":data},out,indent=2,allow_nan=False)
        out.write("\n")

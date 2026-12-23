"""Arithmetic replay only, independent of the classifier runner and of eligibility."""
import json
from pathlib import Path
from .science import cognitive_grid, efficiency_cell, scaling_cell, specimen


def calculate(evidence):
    """One complete cognitive grid and individual cost and waveform cells if available."""
    output = dict(cognitive=None,efficiency=None,scalability=None,biological=None)
    cog = evidence.get("cognitive")
    if cog:
        output["cognitive"] = cognitive_grid(**cog)
    for key,fn in (("efficiency",efficiency_cell),("scalability",scaling_cell)):
        if evidence.get(key):
            output[key] = fn(**evidence[key])
    if evidence.get("biological"):
        output["biological"] = specimen(**evidence["biological"])["experimental_cell"]
    return dict(arithmetic=output,official=False,eligibility="no awards from input flags")


def example():
    return dict(synthetic_fixture=True,
                cognitive=dict(grid=[[.75]*7 for _ in range(21)],
                               organization_evidence=True,structural_evidence=True),
                efficiency=dict(quality=1.,ready_ms=1.,learn_ms=1.,model_bytes=1048576,
                                operations=100000,audited=True),
                scalability=dict(quality=1.,rate=50.,base_rate=100.,state_bytes=200,
                                 base_bytes=100,audited=True),
                biological=dict(sweeps=[[[-60,5,-60],[-60,5,-60],10000]],
                                threshold_mV=0.,experimental=True))


if __name__=="__main__":
    import sys
    data = json.loads(Path(sys.argv[1]).read_bytes())
    print(json.dumps(calculate(data),allow_nan=False,indent=2))

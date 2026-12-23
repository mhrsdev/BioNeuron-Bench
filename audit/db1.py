"""Audit DB1 from geometric sums, without loading the model or its simulator."""
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import math
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MODES = ("linear","site_minus","branch_minus","branch_plus","pool_minus","pool_plus","alias")
STRATA = list(product(("repeat","sibling","other"), (0,3,15), product((.5,1.), repeat=2)))


def analytic(mode, tau, placement, lag, dose):
    # A decaying pair can exceed the knee only for a prefix of the samples.
    mass = dose[0]*math.exp(-lag/tau) + dose[1]
    n = max(0, min(101-2*lag, math.ceil(2*tau*math.log(mass))))
    geometric = math.expm1(-n*.5/tau)/math.expm1(-.5/tau)
    sign = 1 if mode.endswith("plus") else -1
    excess = max(0.,mass-1.)/2
    stats = [sign*excess,excess,sign*(mass*geometric-n)/4]
    zero = [0.,0.,0.]
    if mode.startswith("pool"):
        return zero+stats
    if (mode.startswith("branch") and placement!="other") or (mode=="site_minus" and placement=="repeat"):
        return stats*2
    return zero*2


def bounds(x, interval):
    avg=x[np.random.default_rng(271828).integers(20,size=(10000,20))].mean(axis=1)
    lo,hi=np.percentile(avg,[2.5,97.5])
    np.testing.assert_allclose([interval[k] for k in ("low","mean","high")],[lo,x.mean(),hi],atol=1e-10,rtol=0)


def audit(report):
    assert report['version']=='DB1' and report['official'] is False and report['score'] is None
    assert report['biological_fidelity']=='unverified' and report['energy_j'] is None
    assert report['strata']==json.loads(json.dumps(STRATA))
    assert set(report['arms'])==set(MODES)
    assert report['external']['matched']=='branch_plus'
    starter=ROOT/'bioneuron_bench/dendritic_starter.py'
    assert report['external']['source']==sha256(starter.read_bytes()).hexdigest()
    for mode,arm in report['arms'].items():
        assert len(arm['draws'])==20
        results=[]
        for i,r in enumerate(arm['draws']):
            rng=np.random.default_rng([794123,i])
            tau=4+4*rng.random()
            other=rng.integers(2,size=4)+[2,2,0,0]
            assert i==r['index'] and r['calls']==459 and abs(r['tau_ms']-tau)<1e-12
            assert other.tolist()==r['other']
            addresses=[]
            for i0 in range(4):
                for i1 in [i0,i0^1,other[i0]]:
                    addresses.extend([i0,i1]*6)
            good=sum(i%2==0 or mode!='alias' for i in addresses)
            assert r['changed']==r['isolated']==good and r['addressed']==(12 if mode=='alias' else 24)
            assert (r['single_sha256']==report['arms']['linear']['draws'][i]['single_sha256'])==(mode!='alias')
            expected=np.asarray([analytic(mode,tau,*x) for x in STRATA])
            np.testing.assert_allclose(expected,r['measurements'],rtol=0,atol=1e-10)
            contrast=expected[12:24]-expected[24:]
            assert abs(r['primary']-contrast[3,3])<1e-10
            results.append(contrast)
        results=np.array(results)
        bounds(results[:,3,3],arm['primary'])
        for j in range(12):
            for c,k in enumerate((0,3)):
                bounds(results[:,j,k],arm['contrasts'][j][c])
    print("DB1 verified 5040 strata and 175 intervals; synthetic units only")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use standard Python without optimization")
    p=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'docs/extreme-demo/db1.json'
    audit(json.loads(p.read_bytes()))

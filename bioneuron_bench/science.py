"""Development calculators. No function establishes provenance or official eligibility."""
from math import prod, isfinite, sqrt
import numpy as np


def _amount(x):
    if type(x) not in (int,float) or not isfinite(x) or x<0:
        raise ValueError("expected a nonnegative finite measurement")
    return x


def _quality(x):
    if _amount(x)>1:
        raise ValueError("normalized quality must be in [0,1]")
    return x


def cognitive_grid(grid, *, organization_evidence=False, structural_evidence=False):
    """Per-seed 21 × 7 complete grid. Never substitute a class score for missing evidence."""
    if organization_evidence is not True or structural_evidence is not True:
        return None
    if len(grid)!=21 or any(len(row)!=7 for row in grid):
        raise ValueError("incomplete cognitive grid")
    return 1000*sum(_quality(v) for row in grid for v in row)/147


def efficiency_cell(quality, ready_ms, learn_ms, model_bytes, operations, *, audited=False):
    """Hypothetical cell value given independently audited inputs only."""
    costs = ready_ms,learn_ms,model_bytes,operations
    if audited is not True or None in costs:
        return None
    factors = [1/(1+_amount(c)/a) for c,a in zip(costs,(1.,1.,2**20,100000.))]
    return 1000*_quality(quality)*prod(factors)**.25


def scaling_cell(quality, rate, base_rate, state_bytes, base_bytes, *, audited=False):
    if audited is not True or None in (rate,base_rate,state_bytes,base_bytes):
        return None
    if min(map(_amount,(rate,base_rate,state_bytes,base_bytes)))<=0:
        raise ValueError("positive state sizes and throughput required")
    return 1000*_quality(quality)*sqrt(min(1.,rate/base_rate)*min(1.,base_bytes/state_bytes))


def crossings(voltage_mV, threshold):
    return np.flatnonzero((voltage_mV[:-1]<threshold)&(voltage_mV[1:]>=threshold))+1

def specimen(sweeps, threshold_mV=0., *, experimental=False):
    """Each sweep is (observed mV, predicted mV, Hz), sharing an exact sample clock."""
    tp = n = p = samples = 0
    sse = 0.
    if not isfinite(threshold_mV):
        raise ValueError("invalid threshold")
    for observed,predicted,hz in sweeps:
        if _amount(hz)==0:
            raise ValueError("invalid clock")
        a,b = [np.asarray(v,dtype=float) for v in (observed,predicted)]
        if a.ndim!=1 or len(a)<2 or a.shape!=b.shape or not np.isfinite([a,b]).all():
            raise ValueError("unaligned or invalid voltage")
        ref,test = [crossings(v,threshold_mV) for v in (a,b)]
        n += len(ref)
        p += len(test)
        j = 0
        for step in ref:
            while j<len(test) and test[j]<step-.002*hz:
                j += 1
            if j<len(test) and test[j]<=step+.002*hz:
                tp += 1
                j += 1
        sse += float(np.square(a-b).sum())
        samples += len(a)
    if not samples or not isfinite(sse):
        raise ValueError("empty or invalid specimen")
    rmse = sqrt(sse/samples)
    f1 = 2*tp/(n+p) if n+p else None
    agreement = max(0.,1-rmse/20.)
    score = 500*(agreement+f1) if experimental is True and n else None
    return dict(samples=samples,reference=n,predicted=p,paired=tp,event_f1=f1,
                rmse_mV=rmse,voltage_agreement=agreement,experimental_cell=score)


def dendritic_control(readout):
    """Paired synthetic protocol for a fresh deterministic input-to-response function."""
    def measure(*pulses):
        # Branch, spine, time (ms). One unit impulse at each site.
        y = np.asarray(readout(tuple(pulses)),dtype=float)
        if y.shape!=(61,) or not np.isfinite(y).all():
            raise ValueError("expected 61 finite samples, t=0..60 ms")
        return y.copy()
    base = measure()
    if not np.array_equal(base,measure()):
        raise ValueError("inconsistent resting state")
    rows = []
    first = (0,0,10)
    for branch in (0,1):
        for lag in (0,3,15):
            second = (branch,1,10+lag)
            a,b = measure(first)-base,measure(second)-base
            pair = measure(first,second)-base
            linear = a+b
            rows.append(dict(branch=branch,lag_ms=lag,peak_a=float(a.max()),peak_b=float(b.max()),
                             peak_linear=float(linear.max()),peak_pair=float(pair.max()),
                             residual_max=float(np.abs(pair-linear).max()),
                             area_delta=float((pair-linear).sum())))
    return rows


def toy_branches(pulses, *, nonlinear=False):
    """One synthetic impulse, exponential decay with 5 ms time constant, optional branch square."""
    t = np.arange(61)
    v = np.zeros((2,len(t)))
    for branch,_,onset in pulses:
        v[branch] += np.where(t>=onset,np.exp(-(t-onset)/5),0.)
    if nonlinear:
        v += .2*v*v
    return v.sum(axis=0)

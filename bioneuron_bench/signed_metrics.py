"""Exploratory signed measurements. Never writes to alpha score fields."""
import numpy as np


def signed_binary(y, p):
    """Accuracy, signed excess over chance and descriptive counts for binary outcomes."""
    a,b = np.asarray(y),np.asarray(p)
    if a.ndim!=1 or len(a)==0 or b.shape!=a.shape:
        raise ValueError("aligned, nonempty prediction vector required")
    for raw,v in ((y,a),(p,b)):
        if (v.dtype.kind not in "iu" or not np.isin(v,[0,1]).all() or
                any(isinstance(z,(bool,np.bool_)) for z in raw)):
            raise ValueError("one integer bit per decision required")
    n = int(len(a))
    correct = int((a==b).sum())
    return dict(n=n,correct=correct,accuracy=correct/n,signed=(2*correct-n)/n)


def whole_world(values):
    """The caller must supply nonoverlapping, independent worlds, one row per world."""
    x = np.asarray(values,dtype=float)
    if x.ndim!=1 or len(x)<5 or len(x)>100 or not np.isfinite(x).all():
        raise ValueError("expected five to 100 finite world-level outcomes")
    boots = np.random.default_rng(271828).choice(x,size=(10000,len(x))).mean(1)
    low,high = np.quantile(boots,[.025,.975])
    return dict(values=x.tolist(),mean=float(x.mean()),sd=float(x.std(ddof=1)),
                low=float(low),high=float(high))


def paired_pp(near,far):
    """Join by world ID before taking the percentage-point difference."""
    if near.keys()!=far.keys() or not near:
        raise ValueError("unpaired worlds")
    for value in (*near.values(),*far.values()):
        if type(value) not in (int,float) or not 0<=value<=1:
            raise ValueError("invalid rate")
    ids = sorted(near)
    return dict(worlds=ids,**whole_world([100*(near[k]-far[k]) for k in ids]))

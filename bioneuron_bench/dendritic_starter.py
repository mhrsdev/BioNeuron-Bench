"""Trusted editable response function for the DB1 synthetic assay."""
import numpy as np
from bioneuron_bench.dendritic import adapter_cli


def trace(tau_ms, pulses):
    # Site indices 0,1 share a branch. Indices 2,3 share the other.
    values = np.zeros((7,121),dtype=np.float64)
    for site, onset_ms, strength in pulses:
        start = 2*onset_ms
        time = .5*np.arange(121-start)
        values[site,start:] += strength*np.exp(-time/tau_ms)
    for k in range(2):
        total = values[2*k]+values[2*k+1]
        values[4+k] = total+.5*np.maximum(total-1.,0.)
    values[6] = values[4]+values[5]
    return values


if __name__=="__main__":
    raise SystemExit(adapter_cli(trace,__file__))

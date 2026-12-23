"""Localize DB2 failure using only the first public calibration asset until first fault."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from itertools import groupby
import math
import json
import sys
import numpy as np

HERE=Path(__file__).resolve().parents[1]
ID='f973c050-045b-4f48-a132-5a934477f65b'
PIN='545341690b6f7b7e86f0e049f45ba4ca9b277197cac2271a7c004c95b68d6532'


def localize(folder):
    import h5py
    path=Path(folder)/(ID+'.nwb')
    assert path.is_file() and not path.is_symlink() and path.stat().st_size==23181346
    raw=path.read_bytes()
    assert sha256(raw).hexdigest()==PIN
    with h5py.File(BytesIO(raw),'r') as f:
        def collect(name):
            rows=[g for g in f[name].values() if g.attrs.get('stimulus_description')=='X3LP_Rheo_DA_0']
            mapping={int(np.asarray(g.attrs['sweep_number']).item()):g for g in rows}
            assert len(rows)==len(mapping)==13
            return mapping
        commands=collect('stimulus/presentation')
        voltages=collect('acquisition')
        assert commands.keys()==voltages.keys()
        for number,g in sorted(commands.items()):
            y=voltages[number]
            assert g['electrode']==y['electrode']
            assert g['starting_time'].attrs['rate']==y['starting_time'].attrs['rate']==50000
            data=g['data']
            assert data.attrs['unit']=='amperes' and y['data'].attrs['unit']=='volts'
            x=(data[:].astype(float)*float(data.attrs['conversion'])+float(data.attrs.get('offset',0)))*1e12
            assert np.isfinite(x).all()
            for t in np.flatnonzero(np.diff(x)>1)+1:
                if t<1000 or t+9000>len(x) or np.ptp(x[t-1000:t]) or np.ptp(x[t:t+9000]):
                    continue
                v=y['data']
                window=v[t-1000:t+9000].astype(float)*float(v.attrs['conversion'])+float(v.attrs.get('offset',0))
                assert len(window)==10000 and np.isfinite(window).all()
                start=0
                for value,indices in groupby(window):
                    span=sum(1 for _ in indices)
                    if span>=1000:
                        return dict(sweep=number,onset=int(t),from_initial_pA=float(x[t]-x[0]),
                                    from_previous_pA=float(x[t]-x[t-1]),first_constant_sample=int(t-1000+start),
                                    identical_samples=span,zero=bool(value==0))
                    start+=span
                break
    raise AssertionError('Missing failure')


def main():
    if not __debug__:
        raise RuntimeError('Run without optimization')
    expected=HERE/'docs/extreme-demo/db2-fit.json'
    assert sha256(expected.read_bytes()).hexdigest()=='dd64bb5b89eee7c8b6c87135b5e2c1c88073949a30750f3856620f395e0a5e09'
    d=json.loads(expected.read_bytes())
    assert d['status']=='unavailable' and d['phase']=='fit'
    assert all(d[k] is None for k in ('voltage','events','bns')) and d['official'] is False
    print('Unavailable DB2 receipt verified. No fit, predictions or measured scores.')
    if len(sys.argv)==2:
        evidence=localize(sys.argv[1])
        assert evidence['sweep']==18 and evidence['onset']==30000
        assert evidence['zero'] and evidence['first_constant_sample']==33958
        assert evidence['identical_samples']==5042
        assert math.isclose(evidence['from_initial_pA'],60,abs_tol=1e-5)
        assert math.isclose(evidence['from_previous_pA'],60,abs_tol=1e-5)
        print(evidence)


if __name__=='__main__':
    main()

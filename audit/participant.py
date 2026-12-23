"""Verify the trusted CX4 demonstration against CR1 and HR2 reference evidence."""
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs/extreme-demo'


def pin(b):
    return hashlib.sha256(b).hexdigest()


def inspect(root):
    data=json.loads((root/'results.json').read_bytes())
    assert len(data['ledger'])==len(data['rows'])==100
    assert not data['eligible'] and not data['official'] and data['score'] is None
    assert all(v is None for v in data['physical'].values())
    assert data['source_sha256']==pin((root.parent/'learner.py').read_bytes())
    assert data['scope_lock']==pin((ROOT/'bioneuron_bench/schemas/release-scope.json').read_bytes().rstrip())
    cr=json.loads((DOC/'causal.json').read_bytes())
    hr=json.loads((DOC/'horizon-random.json').read_bytes())
    expected={}
    for c in cr['rows']:
        expected['CR1',c['level'],c['world'],'intervention']=(c['inputs'],c['confusion']['passive'])
    for level in hr['loads']:
        for c in level['cells']:
            for name,row in c['trials'].items():
                expected['HR2',level['k'],c['world'],name]=(row['exposure']['inputs'],row['results']['learner'])
    with (root/'cells.csv').open(encoding='utf8',newline='') as stream:
        rows=list(csv.DictReader(stream))
    counts={}
    for r,tape,fields in zip(data['rows'],data['ledger'],rows,strict=True):
        key=r['panel'],r['setting'],r['world'],r['schedule']
        receipt,ref=expected.pop(key)
        assert not r['eligible'] and not r['official'] and r['storage']=='self_reported'
        assert r['n']==1000 and r['inputs']==receipt
        assert r['trace']==pin(json.dumps(tape,separators=(',',':')).encode())
        for field,x in fields.items():
            assert x==('' if r[field] is None else str(r[field]))
        if key[0]=='CR1':
            assert r['confusion']==ref and len(tape)==1000
            assert all(a==b==r['declared_peak'] for a,_,b in tape)
        else:
            for field in ('predictions','correct','confusion','hits','reads','writes'):
                assert r[field]==ref[field]
            assert len(tape)==1+r['writes']+r['reads']
            assert all(record[-1]==r['declared_peak'] for record in tape)
        counts[key[-1]]=counts.get(key[-1],0)+r['correct']
    assert not expected
    for name in ('index.html','report.md'):
        assert 'Ineligible for ranking' in (root/name).read_text(encoding='utf8')
    return counts


def main(directory):
    demo=directory/'demo'
    other=directory/'external'
    assert {f.name for f in demo.iterdir()}=={f.name for f in other.iterdir()}=={'cells.csv','report.md','index.html','results.json'}
    for f in demo.iterdir():
        assert f.read_bytes()==(other/f.name).read_bytes()
    print('CX4 aligned references',inspect(demo))


if __name__=='__main__':
    assert __debug__
    main(Path(sys.argv[1]))

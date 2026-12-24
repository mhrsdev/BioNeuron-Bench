"""Replay CX5 trusted demo receipts against the pinned TS2 ring and AS1 ordered controls."""
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs/extreme-demo'


def pin(b):
    return hashlib.sha256(b).hexdigest()


def references():
    for name,file,track,control in [('AS1','autonomous','arms','ordered'),
                                    ('TS2','temporal-stream','tracks','ring')]:
        for c in json.loads((DOC/(file+'.json')).read_bytes())['cells']:
            for key,row in c[track].items():
                yield (name,key,c['level'],c['world']),row[control]


def inspect(root,source,omit):
    data=json.loads((root/'results.json').read_bytes())
    expected=dict(references())
    assert data['version']=='CX5' and len(data['ledger'])==len(data['rows'])==len(expected)==240
    assert data['eligible'] is data['official'] is False and data['score'] is None
    assert all(v is None for v in data['physical'].values())
    assert data['source_sha256']==pin(source.read_bytes())
    assert data['scope_lock']==pin((ROOT/'bioneuron_bench/schemas/release-scope.json').read_bytes().rstrip())
    with (root/'cells.csv').open(encoding='utf8',newline='') as stream:
        rows=list(csv.DictReader(stream))
    counts={}
    for r,tape,fields in zip(data['rows'],data['ledger'],rows,strict=True):
        key=r['panel'],r['track'],r['level'],r['world']
        ref=expected.pop(key)
        assert r['eligible'] is r['official'] is False and r['storage']=='self_reported'
        for field,x in fields.items():
            assert x==('' if r.get(field) is None else str(r[field]))
        if omit and key[0]=='AS1':
            assert tape is None and r['status']=='unsupported'
            for k in ('n','correct','declared_peak','first16','transitions','trace','predictions'):
                assert r.get(k) is None
            continue
        assert all(r[k]==v for k,v in ref.items())
        assert r['trace']==pin(json.dumps(tape,sort_keys=True,separators=(',',':')).encode())
        assert len(tape['guesses'])==ref['calls']
        assert pin(bytes(map(int,tape['guesses'])))==ref['predictions']
        assert sum(x[0] for x in tape['charges'])==ref['calls']+1
        assert all(x[1]==r['declared_peak']==r['declared_initial']==r['declared_final'] for x in tape['charges'])
        counts[key[1]]=counts.get(key[1],0)+r['correct']
    assert not expected
    for name in ('index.html','report.md'):
        text=(root/name).read_text(encoding='utf8')
        assert 'Unranked development' in text
        assert text.count('0/5 tested · unsupported')==(24 if omit else 0)
        assert text.count('5/5 tested')==(24 if omit else 48)
    print(root.name,counts)


def main(folder):
    demo,other=folder/'demo',folder/'external'
    assert {p.name for p in demo.iterdir()}=={p.name for p in other.iterdir()}=={'results.json','cells.csv','index.html','report.md'}
    for p in demo.iterdir():
        assert p.read_bytes()==(other/p.name).read_bytes()
    inspect(demo,folder/'learner.py',False)
    inspect(folder/'omitted',folder/'decline.py',True)


if __name__=='__main__':
    assert __debug__
    main(Path(sys.argv[1]))

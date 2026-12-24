"""Independent inventory, grouping and denominator audit for CX7 examples."""
import csv,json,sys
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

TRACKS={'cx2','cx4','cx5','cx6'}


def audit(root,plan,output):
    pin=json.loads(plan.read_bytes())
    report=json.loads((output/'results.json').read_bytes())
    assert report['plan']==pin and report['pin']==sha256(plan.read_bytes().rstrip(b'\n')).hexdigest()
    assert report['eligible'] is False and report['official'] is False and report['score'] is None
    assert set(pin['tracks'])==TRACKS.intersection(p.name for p in root.iterdir())
    if pin['mode']=='declared':
        assert pin['common_source']==sha256((root/'model.py').read_bytes()).hexdigest()
    wanted=defaultdict(list)
    for k,details in pin['tracks'].items():
        folder=root/k
        assert {p.name:sha256(p.read_bytes()).hexdigest() for p in folder.iterdir()}==details['files']
        if pin['mode']=='declared':
            assert sha256((root/(k+'.py')).read_bytes()).hexdigest()==details['source']
        if k=='cx2':
            continue
        obj=json.loads((folder/'results.json').read_bytes())
        assert obj['source_sha256']==details['source'] and obj['scope_lock']==pin['scope']
        for x in obj['rows']:
            if k=='cx4':
                address=(k,x['panel'],x['schedule'],x['setting'])
            elif k=='cx5':
                address=(k,x['panel'],x['track'],x['level'])
                if x['panel']=='AS1' and x['status']=='tested':
                    assert x['n']==x['transitions']-x['filler_n']
                    assert x['correct']==x['transition_hits']-x['filler_hits']
            else:
                address=(k,'AV2',x['mask'],x['ms'])
            wanted[address].append(x)
    fields=('track','panel','condition','setting','status','tested','expected','correct','decisions','nec_signed','check')
    md=(output/'report.md').read_text(encoding='utf8')
    html=(output/'index.html').read_text(encoding='utf8')
    with (output/'cells.csv').open(encoding='utf8',newline='') as f:
        csvrows=list(csv.DictReader(f))
    absent=TRACKS-set(pin['tracks'])
    assert len(report['rows'])==len(csvrows)==len(wanted)+len(absent)+('cx2' in pin['tracks'])
    for row,table in zip(report['rows'],csvrows):
        assert row['eligible'] is False
        expected={**row,'pin':report['pin'],**{k:pin[k] for k in ('model','version','mode')}}
        assert table=={k:'' if v is None else str(v) for k,v in expected.items()}
        text=[str(row[k]) if row[k] is not None else '—' for k in fields]
        assert ' | '.join(text) in md
        assert '<th scope="row">'+text[0]+'</th>'+''.join('<td>'+v+'</td>' for v in text[1:]) in html
        k=row['track']
        if k in absent:
            assert row['status']=='absent' and row['decisions'] is None and row['correct'] is None
            absent.remove(k)
        elif k=='cx2':
            summary=json.loads((root/k/'summary.json').read_bytes())
            assert row['nec_signed']==summary['nec']['arms']['A']['signed']['mean']
            assert row['correct'] is None and row['decisions'] is None
        else:
            rows=wanted.pop(tuple(row[f] for f in fields[:4]))
            assert row['expected']==len(rows)==(1 if k=='cx6' else 5)
            tested=sum(r.get('status','tested')=='tested' for r in rows)
            assert row['tested']==tested
            assert row['nec_signed'] is None
            if tested<len(rows):
                assert row['status']==('partial' if tested else 'unsupported')
                assert row['correct'] is None and row['decisions'] is None
            else:
                assert row['status']=='tested'
                assert row['correct']==sum(r['correct'] for r in rows)
                assert row['decisions']==sum(r['pairs' if k=='cx6' else 'n'] for r in rows)
    assert not absent and not wanted
    print(pin['mode'],len(csvrows),'coverage rows checked',report['pin'])


if __name__=='__main__':
    assert __debug__ and len(sys.argv)==4
    audit(*map(Path,sys.argv[1:]))

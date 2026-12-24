"""Check aggregate outputs from the trusted AV2 paired starter smoke."""
import csv,json,sys
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parents[1]
ORIGINAL=json.loads((HERE/'docs/extreme-demo/agreement.json').read_bytes())
INPUT=sha256((HERE/'docs/extreme-demo/agreement-input.json').read_bytes()).hexdigest()
FIELDS=('ms','mask','status','correct','pairs','signed','fit_ns','loop_ns',
        'p50_ns','p95_ns','p99_ns','input_array_bytes')


def check(folder,source,omitted):
    assert {p.name for p in folder.iterdir()}=={'results.json','cells.csv','index.html','report.md'}
    r=json.loads((folder/'results.json').read_bytes())
    assert r['protocol']=='CX6' and not r['eligible'] and not r['official'] and r['score'] is None
    assert r['inputs']==dict(sha256=INPUT,route='approved-AV2',audio=[192,24],image=[192,24])
    assert r['source_sha256']==sha256(source.read_bytes()).hexdigest()
    text=(folder/'report.md').read_text(encoding='utf8')
    page=(folder/'index.html').read_text(encoding='utf8')
    with (folder/'cells.csv').open(encoding='utf8',newline='') as f:
        table=list(csv.DictReader(f))
    assert len(r['rows'])==len(table)==24 and len(r['ledger'])==6
    expected={(b['prefix_ms'],k):v for b in ORIGINAL['rows']
              for k,v in b['routes']['raw']['conditions'].items()}
    for row,tableline in zip(r['rows'],table):
        key=row['ms'],row['mask']
        target=expected.pop(key)
        assert row['pairs']==576 and not row['eligible']
        assert row['input_array_bytes']==216*8*(16*row['ms']+1026)
        assert row['model_bytes'] is None and row['energy_j'] is None
        assert tableline=={k:'' if v is None else str(v) for k,v in row.items()}
        values=['N/A' if row[k] is None else str(row[k]) for k in FIELDS]
        assert ' | '.join(values) in text
        assert ('<th scope="row">'+values[0]+'</th>'+''.join('<td>'+v+'</td>' for v in values[1:])) in page
        if omitted:
            assert row['status']=='unsupported' and row['calls']==0
            assert row['signed'] is None and row['correct'] is None
            continue
        assert row['calls']==576 and row['status']=='tested'
        assert row['correct']==target['correct'] and abs(row['signed']-(row['correct']/288-1))<1e-12
        assert [[row['tn'],row['fp']],[row['fn'],row['tp']]]==target['confusion']
        assert 0<=row['p50_ns']<=row['p95_ns']<=row['p99_ns']<=row['loop_ns']
    assert not expected
    print(folder.name,sum(r['calls'] for r in r['rows']),'calls, four exports checked')


if __name__=='__main__':
    assert __debug__
    root=Path(sys.argv[1])
    for k in ('demo','external','omitted'):
        check(root/k,root/('decline.py' if k=='omitted' else 'learner.py'),k=='omitted')

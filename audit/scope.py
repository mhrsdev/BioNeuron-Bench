"""SC1 independent join of frozen D1 rows to the public inventory and source pins."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import csv
import json

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / 'docs'
MATRIX = DOC / 'release-scope'
PACKAGE = ROOT / 'bioneuron_bench'


def fingerprint(path):
    return sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()


def verify():
    assert __debug__
    m=json.loads((MATRIX/'matrix.json').read_bytes())
    lock=json.loads((PACKAGE/'schemas/release-scope.json').read_bytes())
    ref=DOC/'bns13/reference.json'
    assert not m['eligible'] and not m['official']
    assert m['verified_replicate_rows']==0 and m['required_replicate_rows']==2220
    content=json.loads(ref.read_bytes())
    canonical=json.dumps(content,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()
    assert sha256(canonical).hexdigest()==lock['reference_sha256']==m['reference_sha256']
    assert {p.relative_to(PACKAGE).as_posix():fingerprint(p)
            for glob in ('*.py','schemas/*.schema.json') for p in PACKAGE.glob(glob)}==lock['package']
    assert len(lock['receipts'])==len(m['evidence'])==28
    for k,v in m['evidence'].items():
        p=ROOT/v['path']
        assert p.resolve().is_relative_to(DOC)
        assert fingerprint(p)==v['sha256_lf']==lock['receipts'][k]
    with (MATRIX/'matrix.csv').open(encoding='utf-8',newline='') as f:
        records=list(csv.DictReader(f))
    expected=[]
    tally=Counter()
    assert len(m['rows'])==len(records)==444
    for r,c in zip(m['rows'],records,strict=True):
        assert r['required_replicates']==list(range(5)) and not r['verified_replicates']
        assert c['replicate_ids']=='0 1 2 3 4' and not c['verified_ids']
        assert json.loads(c['required_json'])==r['required']
        assert c['receipts'].split()==r['receipt_refs']
        assert set(r['receipt_refs'])<=set(m['evidence'])
        assert set(c['blockers'].split())==set(r['blockers'])<=set(m['gates'])
        assert set(r['blockers'])>={'identity','policy','judge','isolation','coverage'}
        assert c['full_endpoint']==r['full_endpoint']=='unsupported'
        for key in ('category','domain','test','level','relation','gap','arithmetic'):
            assert c[key]==str(r[key])
        tally[r['relation']]+=1
        for rep in range(5):
            expected.append(dict(r['required'],category=r['category'],test=r['test'],level=r['level'],replicate=rep))
    assert expected==content['cells']
    assert len({(c['category'],c['test'],c['level'],c['replicate']) for c in expected})==2220
    assert m['supplementary']['relation']=='component' and m['supplementary']['protocol']=='D2'
    print('SC1',len(expected),'required, zero verified;',dict(tally))


if __name__=='__main__':
    verify()

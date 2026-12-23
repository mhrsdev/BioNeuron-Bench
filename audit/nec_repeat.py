"""Cross-check the registered confidence edit, temporal counters and both files.

Run on the trusted example's work directory. No model or verifier import.
"""
from functools import partial
from hashlib import sha256
import gzip
import json
from pathlib import Path
import sys

from .nec_bns import main
from .nec_custom import replay


def read(path):
    return json.loads(path.read_bytes())


def verify(root):
    assert __debug__
    example = Path(__file__).resolve().parents[1]/'bioneuron_bench'/'nec_starter.py'
    before = example.read_bytes().replace(b'\r\n', b'\n')
    expression = b'float((1 + abs(value))/2)'
    assert before.count(expression) == 1
    learner = (root/'learner.py').read_bytes()
    assert learner.replace(b'\r\n', b'\n') == before.replace(expression, b'0.75')
    outcome = read(root/'repeat.json')
    assert outcome['repeatable'] and not outcome['official'] and not outcome['eligible']
    assert outcome['bns'] is None and outcome['rows']['mismatches'] == 0
    assert outcome['rows']['first'] is None
    skip = ['duration_ms', 'latency_ms', 'ram_bytes']
    assert outcome['ignored_tick_fields'] == skip
    traces = []
    for folder, meta in zip(('first','second'),outcome['runs'],strict=True):
        run = root/folder
        manifest = read(run/'manifest.json')
        assert meta['manifest_sha256'] == sha256((run/'manifest.json').read_bytes()).hexdigest()
        assert meta['source_sha256'] == sha256(learner).hexdigest() == manifest['source_sha256']
        for f in ('summary.json','stages.csv','report.md','index.html','panel.json',
                  'disclosure.json','trace.jsonl.gz'):
            assert sha256((run/f).read_bytes()).hexdigest() == manifest['files'][f]
        assert read(run/'summary.json')['nec']['arms']['A']['signed']==meta['signed']
        traces.append(run/'trace.jsonl.gz')
        assert meta['trace_sha256'] == manifest['files']['trace.jsonl.gz']
    assert outcome['runs'][0]['trace_sha256'] != outcome['runs'][1]['trace_sha256']
    # Independent scalar decisions, dose, weights, arithmetic and paired intervals.
    main(root/'first',partial(replay, fixed_confidence=.75))
    hashed = sha256()
    n = 0
    with gzip.open(traces[0]) as left, gzip.open(traces[1]) as right:
        for a,b in zip(left,right,strict=True):
            x,y = json.loads(a),json.loads(b)
            if x['tick']==0:
                results,anchors,times = [],[],[0.,0.]
            if x['kind']=='test' and x['target'] is not None:
                results.append(int(x['target']==x['prediction']))
                if x['task']=='anchor':
                    anchors.append(results[-1])
            block = len(anchors)//32
            assert x['retention']==(sum(anchors[32*(block-1):32*block])/32 if block else None)
            assert x['answerable_seen']==len(results)
            last = results[-32:]
            for array,k in ((last,'moving'),(results,'cumulative')):
                assert x[k]==(sum(array)/len(array) if array else None)
            for i,r in enumerate((x,y)):
                times[i]+=r['latency_ms']
                assert times[i]==r['duration_ms'] and 0 < r['ram_bytes'] < 512*2**20
                for k in skip:
                    del r[k]
            assert x==y
            hashed.update(json.dumps(x,separators=(',',':'),sort_keys=True,allow_nan=False).encode()+b'\n')
            n+=1
    assert n == outcome['rows']['ticks'] == 257380
    assert outcome['rows']['digests']==[hashed.hexdigest()]*2
    published = read(Path(__file__).resolve().parents[1]/'docs'/'nec-custom-example'/'repeat.json')
    assert outcome['rows']==published['rows']
    print('Verified paired ticks',n,hashed.hexdigest())


if __name__=='__main__':
    verify(Path(sys.argv[1]))

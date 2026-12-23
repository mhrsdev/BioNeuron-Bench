"""Development bundle format. Validate data only. Never load a submitted model."""
import argparse
import csv
import hashlib
import html
import io
import json
from pathlib import Path
import stat
import sys

from jsonschema import Draft202012Validator
import numpy as np

from .tasks import AXES, MECHANISMS, generate

VERSION = '0.1.0a1'
SCHEMAS = Path(__file__).with_name('schemas')
LIMIT = 96 * 1024**2
NAMES = {'manifest.json','model_config.json','results.json','metrics.csv',
         'per_sample_results.jsonl','learning_curves.csv','resource_usage.csv',
         'environment.json','evidence/receipt.json','checksums.sha256','REPORT.md','REPORT.html'}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def unique(pairs):
    d = dict(pairs)
    require(len(d) == len(pairs), 'duplicate key')
    return d


def loads(raw):
    obj = json.loads(raw.decode('utf8'), object_pairs_hook=unique)
    json.dumps(obj, allow_nan=False)
    return obj


def encode(obj):
    return (json.dumps(obj, allow_nan=False, sort_keys=True, ensure_ascii=False,
                       separators=(',', ':'))+'\n').encode()


def schema(key):
    return Draft202012Validator(loads((SCHEMAS/(key+'.schema.json')).read_bytes()))


def validate(key, obj):
    if not schema(key).is_valid(obj):
        raise ValueError('invalid '+key+' schema')
    return obj


def safe(path, exists=True):
    path = Path(path)
    require('..' not in path.parts, 'parent traversal')
    for item in [*reversed(path.parents), path]:
        if item == path and not exists and not item.exists() and not item.is_symlink():
            continue
        st = item.lstat()
        require(not stat.S_ISLNK(st.st_mode) and
                not getattr(st, 'st_file_attributes', 0) & 1024, 'link')
    return path


def read(path):
    path = safe(path)
    st = path.stat()
    require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and st.st_size <= LIMIT, 'unsafe file')
    return path.read_bytes()


def table(rows):
    buf = io.StringIO(newline='')
    csv.writer(buf, lineterminator='\n').writerows(rows)
    return buf.getvalue().encode()


def schedule(config):
    axes = config['axes']
    require(set(axes) <= set(AXES)-MECHANISMS, 'unsupported exercise')
    require(len(set(p['key'] for p in config['parameters'])) == len(config['parameters']), 'parameter')
    levels = config['levels']
    return [(a,l,i,w) for a in axes for l in levels for i in range(config['seed_count'])
            for w in ((16,64,256) if a == 'scalability' else (16,))]


def calculate(manifest, config, environment, receipt, rows):
    validate('manifest', manifest)
    validate('model_config', config)
    validate('environment', environment)
    validate('receipt', receipt)
    plan = schedule(config)
    require(len(receipt['cells']) == len(plan), 'cell count')
    schema_row = schema('sample')
    metrics = [['cell','axis','level','seed_index','width','accuracy','balanced_accuracy','quality']]
    budget = [['cell','rss_bytes','vram_bytes','predict_ns','learn_ns','joules']]
    curves = [['cell','trial','query_count','cumulative_correct']]
    per_seed = [[] for _ in range(config['seed_count'])]
    raw, pairs = [], []
    evidence = io.BytesIO()
    for i, (spec, rec) in enumerate(zip(plan, receipt['cells'])):
        a, l, n, w = spec
        require(tuple(rec[k] for k in ('axis','level','index','width')) == spec, 'run schedule')
        ds, ms = [int(np.random.SeedSequence(s).generate_state(1)[0])
                  for s in ([153, AXES.index(a), l, n], [917, n])]
        require([rec['data_seed'],rec['model_seed']] == [ds,ms], 'seed mismatch')
        pairs.append([ds, ms])
        trials = generate(a, l, ds, w)
        require(len(trials) == rec['rows'], 'trial count')
        h = hashlib.sha256()
        total = [0, 0]
        hits = [0, 0]
        predict_ns = learn_ns = 0
        for j, t in enumerate(trials):
            row = next(rows, None)
            require(schema_row.is_valid(row), 'sample schema')
            require(type(row['prediction']) is int and row['prediction'] in (0, 1), 'bad class')
            require([row[k] for k in ('cell','index','phase','target','scored','feedback')] ==
                    [i, j, t.phase, t.target, t.score, bool(t.feedback and config['feedback'])], 'trial')
            require(row['feedback'] == (row['learn_ns'] is not None), 'feedback clock')
            require(row['end_ns'] >= row['predict_ns'], 'clock')
            predict_ns += row['predict_ns']
            learn_ns += row['learn_ns'] or 0
            h.update(t.x.astype('<f8').tobytes())
            h.update(f'/{t.target}/{t.phase}/{int(t.feedback)}/{int(t.score)}'.encode())
            if t.score:
                total[t.target] += 1
                hits[t.target] += int(t.target == row['prediction'])
                curves.append([i,j,sum(total),sum(hits)])
            evidence.write(encode(row))
        require(min(total) > 0 and h.hexdigest() == rec['stream_hash'], 'stream')
        acc = sum(hits)/sum(total)
        ba = sum(x/y for x,y in zip(hits,total))/2
        q = max(0., 2*ba-1)
        metrics.append([i,a,l,n,w,acc,ba,q])
        per_seed[n].append(ba)
        budget.append([i,rec['ram_bytes'],rec['vram_bytes'],predict_ns,learn_ns,rec['energy_joules']])
        raw.append(dict(cell=i, accuracy=acc, balanced_accuracy=ba, quality=q, scored=sum(total)))
    require(next(rows, None) is None, 'extra row')
    require(sha(json.dumps(pairs).encode()) == receipt['seeds_sha256'], 'seed hash')
    values = np.array([sum(a)/len(a) for a in per_seed])
    ix = np.random.default_rng(271828).integers(len(values), size=(10000,len(values)))
    ci = np.percentile(values[ix].mean(1), [2.5,97.5]).tolist()
    summary = validate('results', dict(status='development', official=False,
                       mean=float(values.mean()), std=float(values.std(ddof=1)), interval=ci,
                       per_seed=values.tolist(), failures=len(manifest['failed_attempts']), raw=raw))
    text = ('# Development receipt\n\nNo official score or participant rank.\n\n'
            f'{len(plan)} cells over {len(values)} public seeds.\n\n'
            f'Mean balanced accuracy {summary["mean"]:.6f} (95% interval {ci[0]:.6f} to {ci[1]:.6f}).\n\n'
            f'Sample standard deviation {summary["std"]:.6f}. Earlier failed attempts {summary["failures"]}.\n\n'
            'See manifest.json for identity and limitations, resource_usage.csv for costs. '
            'Blank resource fields mean unavailable. No execution attestation.\n')
    webpage = ('<!doctype html><html lang="en"><meta charset="utf-8">'
               '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'">'
               '<title>Development receipt</title><pre>'+html.escape(text)+'</pre></html>\n')
    files = {'manifest.json': encode(manifest), 'model_config.json': encode(config),
             'environment.json': encode(environment), 'results.json': encode(summary),
             'metrics.csv': table(metrics), 'resource_usage.csv': table(budget),
             'learning_curves.csv': table(curves), 'per_sample_results.jsonl': evidence.getvalue(),
             'evidence/receipt.json': encode(receipt), 'REPORT.md': text.encode(),
             'REPORT.html': webpage.encode()}
    files['checksums.sha256'] = ''.join(f'{sha(data)}  {k}\n'
        for k,data in sorted(files.items())).encode()
    require(set(files) == NAMES and sum(map(len,files.values())) <= LIMIT, 'size')
    return files


def check(root, expected):
    root = safe(root)
    require(set(p.name for p in root.iterdir()) == {k.split('/')[0] for k in NAMES}, 'file set')
    require([p.name for p in safe(root/'evidence').iterdir()] == ['receipt.json'], 'evidence set')
    require(sum((root/k).lstat().st_size for k in NAMES) <= LIMIT, 'size')
    files = {k:read(root/k) for k in NAMES}
    require(sha(files['checksums.sha256']) == expected, 'external receipt')
    objects = [loads(files[k+'.json']) for k in ('manifest','model_config','environment','evidence/receipt')]
    rows = (loads(s) for s in io.BytesIO(files['per_sample_results.jsonl']))
    require(calculate(*objects, rows) == files, 'recomputation failed')
    return dict(status='verified development bundle', official=False, sha256=expected)


def pack(root, original, metadata, params, hardware, accelerator):
    root = safe(root, False)
    require(not root.exists(), 'target exists')
    source = loads(original)
    cfg = source['config']
    require(cfg['name'] == metadata['name'] and source['official'] is False, 'identity')
    config = dict(axes=cfg['axes'], levels=cfg['levels'], seed_count=cfg['seeds'],
                  feedback=cfg['feedback'], parameters=params)
    environment = {k:source['environment'][k] for k in
                   ('os','machine','python','numpy','psutil','logical_cpus','ram_bytes')}
    environment.update(hardware=hardware, accelerator=accelerator)
    cells = []
    for m in source['results']:
        require(m['status'] == 'tested', 'failed or unsupported')
        cell = {k:m[k] for k in ('axis','level','index','width','data_seed','model_seed','stream_hash')}
        cell.update(rows=len(m['rows']), ram_bytes=m['rss_sampled_bytes'],
                    vram_bytes=m['vram_peak'], energy_joules=None)
        cells.append(cell)
    receipt = dict(cells=cells, source_report_sha256=sha(original), seeds_sha256=source['seed_commitment'])

    def rows():
        for i,m in enumerate(source['results']):
            for j,phase,p,y,scored,learn,t,e,u in m['rows']:
                require(scored in (0,1) and learn in (0,1), 'flags')
                yield dict(cell=i,index=j,phase=phase,prediction=p,target=y,scored=bool(scored),
                           feedback=bool(learn),predict_ns=t,end_ns=e,learn_ns=u)

    files = calculate(metadata, config, environment, receipt, rows())
    for cell, computed in zip(source['results'], loads(files['results.json'])['raw']):
        for key in ('balanced_accuracy','accuracy','quality'):
            require(abs(cell[key]-computed[key]) < 1e-12, 'inconsistent metric')
    root.mkdir()
    (root/'evidence').mkdir()
    for path, content in files.items():
        with (root/path).open('xb') as f:
            f.write(content)
    return sha(files['checksums.sha256'])


def sample(root, commit):
    from .engine import run
    from .baselines import REGISTRY
    name = 'statistical'
    raw = run(REGISTRY[name], name=name, axes=['pattern'], levels=[1], seeds=5)
    meta = dict(name=name, architecture='Online Euclidean class means',
                developer='BioNeuron-Bench contributors', model_version=VERSION,
                benchmark_version=VERSION, commit=commit,
                model_sha256=sha(Path(__file__).with_name('baselines.py').read_bytes()),
                neuron_type='none', neurons=0, synapses=0, trainable_parameters=32,
                state_variables=34, learning='incremental mean', pretrained=False,
                training_data='synthetic stream only', preprocessing='identity', precision='float64',
                track='A', memory='internal', official=False, failed_attempts=[],
                limitations=['Single public pattern task. No hardware score or secret seeds.'])
    return pack(root, encode(raw), meta, [{'key':'distance','value':'Euclidean'}], 'CPU', 'none')


def main(argv=None):
    parser = argparse.ArgumentParser(prog='bioneuron-submit')
    sub = parser.add_subparsers(dest='kind',required=True)
    sample_cmd = sub.add_parser('sample')
    sample_cmd.add_argument('--out', required=True)
    sample_cmd.add_argument('--commit', required=True)
    review = sub.add_parser('validate')
    review.add_argument('directory')
    review.add_argument('--expect', required=True)
    export = sub.add_parser('pack')
    for option in ('run','manifest','model','parameters','hardware','accelerator','out'):
        export.add_argument('--'+option,required=True)
    args = parser.parse_args(argv)
    try:
        if args.kind == 'sample':
            print(sample(args.out, args.commit))
        elif args.kind == 'validate':
            print(json.dumps(check(args.directory, args.expect)))
        else:
            meta = validate('manifest', loads(read(args.manifest)))
            require(sha(read(args.model)) == meta['model_sha256'], 'artifact digest')
            print(pack(args.out, read(args.run), meta, loads(read(args.parameters)),
                       args.hardware, args.accelerator))
    except (ValueError, KeyError, OSError, TypeError, RecursionError, OverflowError) as exc:
        print('Rejected bundle:', type(exc).__name__, file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())

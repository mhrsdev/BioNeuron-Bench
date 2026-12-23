"""Replay the specific trusted CX2 starter using scalars and public stimuli.

The module reads evidence only. It never loads learner code.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys

from .nec_bns import check_stage, close, digest, main
from bioneuron_bench.nec_world import LIMITS


def replay(rows, arm, record, world, events, fixed_confidence=None):
    weights = [0.] * 256
    memory = [0.] * 256
    controls = arm in 'ZR'
    n = live_index = 0
    history = []
    signed = []
    for stage in range(1, 6):
        start = n
        ordinal = 0
        for e in (x for x in events if x.stage == stage):
            boundary = e.kind == 'boundary'
            if boundary and arm not in 'BDS':
                continue
            for part in range(16 if boundary else 1):
                r = rows[n]
                assert (r['world'], r['arm'], r['stage'], r['tick']) == (world, arm, stage, n)
                n += 1
                kind = 'rest' if boundary else e.kind
                live = kind not in ('fault', 'rest')
                feedback = bool(live and e.feedback)
                assert (r['kind'], r['feedback'], r['target'], r['task']) == (
                    kind, feedback, None if boundary else e.target, 'rest' if boundary else e.task)
                dose = .5 if live and stage > 1 and ordinal < 24 and arm in 'CD' else 0.
                pred = conf = None
                delta = ops = 0
                if live:
                    ordinal += 1
                    live_index += 1
                    key = e.args[0] if e.op == 'read' else 255
                    v = weights[key]
                    if controls:
                        pred, conf, ops = (0, .5, 1) if arm == 'Z' else (None, 0., 1)
                    else:
                        ops = 4
                        pred, conf = (None, 0.) if abs(v) < 1/8 else (int(v > 0), .5 + abs(v)*.5)
                    if not controls and pred is not None and fixed_confidence is not None:
                        conf = fixed_confidence
                    if feedback and not controls:
                        gain = (1+dose)/2
                        label = 2*e.target - 1
                        weights[key] = (1-gain)*v + gain*label
                        memory[key] = .75*memory[key] + .25*label
                        delta = abs(weights[key]-v)
                        ops += 8
                elif boundary:
                    ops = 64
                    if arm != 'S':
                        for k in range(16*part,16*part+16):
                            old = weights[k]
                            weights[k] = (memory[k]+old)/2
                            delta += abs(old-weights[k])
                elif not controls:
                    ops = len(e.args)
                    for k in e.args:
                        delta += abs(weights[k])
                        weights[k] = 0.
                if not boundary:
                    history.append([r[k] for k in ('live_index','stage','prediction','confidence','ops','weight_l1')])
                assert r['live_index'] == live_index and r['prediction'] == pred
                assert r['modulation'] == dose and r['ops'] == ops
                assert ops <= r['budget'] == (LIMITS[stage-1] if live else 64)
                assert r['state_bytes'] == 4096
                close(r['weight_l1'], delta)
                if live:
                    close(r['confidence'], conf)
                else:
                    assert r['confidence'] is None
        signed.append(check_stage(rows[start:n],record['stages'][stage-1]))
    assert n == len(rows) and digest(history) == record['live_sha256']
    return signed


if __name__ == '__main__':
    root = Path(sys.argv[1])
    manifest = json.loads((root/'manifest.json').read_bytes())
    assert manifest['source_sha256'] == sha256(Path(sys.argv[2]).read_bytes()).hexdigest()
    assert manifest['bns'] is None and manifest['official'] is False
    for name in ('summary.json','stages.csv','report.md','index.html','panel.json',
                 'disclosure.json','trace.jsonl.gz'):
        assert manifest['files'][name] == sha256((root/name).read_bytes()).hexdigest()
    main(root, replay)

"""Replay small trusted reference runs and verify score and order independently."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bioneuron_bench.baselines import REGISTRY, READOUT_CONTROLS
from bioneuron_bench.engine import run
from audit.verify import verify


def receipts():
    tables = {}
    shared = None
    for name, factory in {**REGISTRY, 'adaptive_output': READOUT_CONTROLS['adaptive_output']}.items():
        def trial():
            report = run(factory, axes=['pattern','logical'], levels=[1], seeds=5, name=name)
            assert verify(report) == 10
            return [{
                'hash': x['stream_hash'],
                'ba': x['balanced_accuracy'],
                'predictions': ''.join(str(row[2]) for row in x['rows']),
            } for x in report['results']]

        first = trial()
        if first != trial():
            raise ValueError('replay mismatch')
        hashes = [x['hash'] for x in first]
        if shared is not None and shared != hashes:
            raise ValueError('unpaired streams')
        shared = hashes
        tables[name] = first
    return tables


if __name__ == '__main__':
    rows = receipts()
    for name, cells in rows.items():
        print(name, [round(sum(x['ba'] for x in cells[j:j+5])/5, 6) for j in (0, 5)])
    a, b = rows['local_snn'], rows['adaptive_output']
    print('changed decisions', sum(left != right for x,y in zip(a,b)
          for left,right in zip(x['predictions'], y['predictions'])))

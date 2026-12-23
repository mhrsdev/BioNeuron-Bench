"""Fail closed on changed public alpha source, fixtures and control documents."""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT/'FREEZE.json'
RULES = '6bce8ec58d9e54dd655bd31253f0a2f1bbda32fe64a184e1e20d7c094da79446'


def inventory():
    patterns = ('*.md','LICENSE','pyproject.toml','.gitignore','.gitattributes',
                '.github/workflows/*.yml','audit/*.py','audit/*.md','tests/*.py','docker/*','judge/*',
                'bioneuron_bench/*.py','bioneuron_bench/schemas/*.json','docs/*',
                'docs/kar-example/*','examples/submission/*','examples/submission/evidence/*')
    paths = set()
    for pattern in patterns:
        for item in ROOT.glob(pattern):
            if item.is_symlink():
                raise ValueError('unexpected symlink')
            if item.is_file():
                paths.add(item)
    result = {p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted(paths, key=lambda p:p.relative_to(ROOT).as_posix())}
    if result.get('RULES.md') != RULES:
        raise ValueError('rules require a separate decision')
    return {'release':'v0.2.0-alpha.1','official':False,'sha256':result}


if __name__=='__main__':
    data = inventory()
    if sys.argv[1:] == ['--write']:
        with FILE.open('x', encoding='utf8', newline='\n') as fp:
            json.dump(data, fp, indent=2)
            fp.write('\n')
    elif sys.argv[1:] or json.loads(FILE.read_bytes()) != data:
        raise SystemExit('different alpha inventory')
    print(len(data['sha256']), 'frozen files, rules', RULES)

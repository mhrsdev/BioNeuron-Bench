"""Check the development container contract from inside the smoke run."""
from pathlib import Path
import os
import subprocess
import sys

assert os.geteuid() != 0
assert os.statvfs('/').f_flag & os.ST_RDONLY
assert set(os.listdir('/sys/class/net')) <= {'lo'}
assert not Path('/var/run/docker.sock').exists()
assert not os.environ.get('GITHUB_TOKEN')
status = dict(row.split(':', 1) for row in Path('/proc/self/status').read_text().splitlines() if ':' in row)
assert int(status['CapEff'], 16) == 0 and int(status['NoNewPrivs']) == 1
print('Verified unprivileged, read-only, no external network interface.', flush=True)
subprocess.run([sys.executable, '-I', '-B', 'audit/smoke.py'], check=True, timeout=75)

# Extreme X1a | Run, inspect, contribute

Use Python 3.12. Create an isolated environment and record the full revision before executing **reviewed code only**. Python adapters run in process and can access their host. No private submissions, judge secrets or unreleased examples belong here.

```sh
git clone --branch v1.0.0-rc.1 --single-branch https://github.com/mhrsdev/BioNeuron-Bench.git
cd BioNeuron-Bench
git rev-parse HEAD
python -m venv .venv
```

Activate with `source .venv/bin/activate` on Linux or `.\.venv\Scripts\Activate.ps1` in PowerShell. From the repository root run

```sh
python -m pip install numpy==2.2.6 psutil==7.0.0 jsonschema==4.25.1
python -m pip install .
python -B -m unittest discover -s tests
python -B -m bioneuron_bench.extreme --feedback partial --out local-demo
python -B -m audit.extreme_replay core local-demo partial
```

Use new output directories for full and none. The runner emits scored events, a summary CSV, JSON, Markdown and a local HTML report. Each mode includes all actual writes and queries, even at the longest horizon.

The [release candidate guide](../QUICKSTART.md) also covers the separate 20-index diagnostics and [BNS13-D1](BNS13_GUIDE.md). The historical X1a five-domain calculation below remains distinct.

## Adapter contract

Use a no-argument factory. Each stream starts with `reset(seed,40,4)`. A model receives a copied read-only int16 vector of length 40 at each tick. Return an integer 0–3 before any due feedback. Retain bounded state across calls, including unscored writes. Teaching delivers the original tick, observation copy and class after commitment. Keep the past observation associated with each delayed update. There is no reset between Grand levels. [Encoding and schedule](EXTREME.md) · [Nine implementations](../bioneuron_bench/frontier_models.py)

```python
from bioneuron_bench.extreme import run

class Frequency:
    def reset(self, seed, input_dim, n_classes):
        self.counts = [0] * n_classes

    def predict(self, x):
        return self.counts.index(max(self.counts))

    def learn(self, tick, x, label):
        self.counts[label] += 1

    def resources(self):
        return {"label_counters": len(self.counts)}

run(models={"frequency": Frequency}, tracks=("composition", "adaptation"),
    feedback="partial", out="local-frequency")
```

This is an input-blind control. Its partial profile cannot qualify for awards. No feedback reaches composition. Keep model version, feedback mode, training exposure and hardware constant for comparisons. An adapter declaration does not establish device use.

## Evidence map

- [Partial](extreme-demo/core/REPORT.md), [full](extreme-demo/full/REPORT.md), [none](extreme-demo/none/REPORT.md) and [nine family calibration](extreme-demo/frontier/REPORT.md). Run `python -B -m audit.extreme_archive` to verify decompressed hashes and replay 2,520 cells. [Scaling](frontier-scale.json) and [teaching](p1.json) are separate controls. [Findings](EXTREME_FIXTURES.md).
- [Explicit auxiliary knowledge](EXTREME_KX1_RESULTS.md). Run `python -B -m audit.knowledge docs/extreme-demo/kx1.json`. [Continual learning](EXTREME_CX1_RESULTS.md) tracks retention and interference.
- [Proposed arithmetic](EXTREME_BNS_UPDATE.md) requires all 1,320 reviewed cells before returning even a candidate number. Each of five domains reports 0–1,000. Multiply the geometric mean of their normalized values by 100,000, capped at twice the weakest normalized value times 100,000. Discount only positive quality for cost. A measured zero in one domain makes the composite zero. Missing evidence yields no score.
- [Independent checks and release blockers](EXTREME_GATES.md). The [earlier alpha](https://github.com/mhrsdev/BioNeuron-Bench/releases/tag/v0.2.0-alpha.1) remains separate.

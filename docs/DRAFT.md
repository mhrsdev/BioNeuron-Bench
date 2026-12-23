# Development reference board

[All paired rows](paired.csv) · [Task contract](../METHODOLOGY.md) · [Scoring](SCORING.md) · [Reference architectures](BASELINES.md)

Public diagnostic on synthetic inputs. No eligible submissions, official ranking or overall score. The table is in registry order. The model names describe implementation choices. They imply neither biological validity nor clinical usefulness.

| Adapter | Raw balanced accuracy % (95% interval) | Partial index (95% interval) |
|---|---:|---:|
| random | 50.29 (49.58–50.87) | 59.7 (53.1–65.6) |
| statistical | 60.82 (60.16–61.47) | 387.5 (378.4–396.7) |
| lif | 60.68 (60.21–61.44) | 365.3 (356.2–375.8) |
| adaptive | 60.91 (60.36–61.46) | 373.9 (366.8–382.4) |
| mlp | 64.62 (62.97–66.28) | 373.4 (350.3–401.3) |
| local_snn | 63.89 (63.33–64.51) | 342.0 (335.7–350.6) |
| biophysical | 61.08 (60.42–61.74) | 387.2 (380.7–393.7) |

Each row averages 19 prediction exercises × seven levels per seed across five paired worlds. Binary chance is 50%. The interval resamples the five whole seeds and is descriptive. **Clipping each individual cell creates a positive null bias.** The random control reaches nearly 60 index points despite near-chance accuracy. It can even change method ordering. The preregistered formula remains intact. Any future change to aggregate signed above-chance gains before clipping requires a new version and validation. See the symmetric-null regression test in [test_development.py](../tests/test_development.py).

Every adapter generated 910 rows. Of those, 665 predictive cells contribute to this table, 140 resource-profile cells have predictions only and 105 mechanism cells are unsupported. The classification runner lacks independently verified cost and biological evidence. Each main scale remains unavailable. Zero failed cells. The CSV retains all statuses, unrounded paired points, and SHA-256 over one unsigned prediction byte per trial including support and delays. No timing or machine identifiers enter this file.

## Reproduce

Core and independent replay source [6f3b622](https://github.com/mhrsdev/BioNeuron-Bench/commit/6f3b622), numerical environment NumPy 2.2.6, CPython 3.12, psutil 7.0, single BLAS thread. Run the [panel helper](../bioneuron_bench/panel.py) from the release checkout and independently check every report using the audit tool.

```sh
python -B -m bioneuron_bench.panel public-panel
python -B audit/verify.py public-panel/statistical/report.json
```

Repeat the second command for every listed adapter. The archived paired CSV digest is `5a872404c18ee450e167b954b520ea782558a220ddcb47c25804155fa2a765c8` using LF. Hardware and numeric library differences can alter ties, predictions and therefore digests. Generate a new directory for each attempt.

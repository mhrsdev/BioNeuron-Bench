# Signed diagnostic on archived paired predictions

[Contract](SIGNED.md) · [Calculator d032c81](https://github.com/mhrsdev/BioNeuron-Bench/commit/d032c81) · [Per-world outcomes](r2.json)

Run `python -m bioneuron_bench.calibration docs/paired.csv --out r2-local.json`. The calculator rejects input bytes differing from the archived CSV. This is a sensitivity analysis on known development data. No new inference was performed, no weights were selected and no score in the released version changed.

| Reference | Balanced accuracy % | Signed excess and 95% interval | Archived partial | Final-only clipping illustration |
|---|---:|---:|---:|---:|
| random | 50.29 | .0058 (−.0084 to .0174) | 59.71 | 5.76 |
| statistical | 60.82 | .2165 (.2031 to .2294) | 387.47 | 216.48 |
| lif | 60.68 | .2136 (.2042 to .2229) | 365.32 | 213.63 |
| adaptive | 60.91 | .2183 (.2073 to .2293) | 373.93 | 218.26 |
| mlp | 64.62 | .2924 (.2593 to .3256) | 373.43 | 292.45 |
| local_snn | 63.89 | .2778 (.2667 to .2901) | 342.04 | 277.82 |
| biophysical | 61.08 | .2216 (.2084 to .2349) | 387.22 | 221.62 |

The signed interval for the random control contains zero. Early positive clipping gives a much higher numerical value to the same predictions. A constant predictor on a complete binary cell has balanced accuracy .5 and signed excess zero. Uniform chance has expected signed excess zero. These are different null controls. An observed empirical mean need not vanish.

The archived partial value for the statistical reference exceeds the MLP value even though the latter has higher mean balanced accuracy. This ordering change arises from aggregation. The signed diagnostic is exactly a linear transformation of balanced accuracy. It adds interpretability around chance, no independent information. Results remain exploratory and cannot be used to confer official standing.

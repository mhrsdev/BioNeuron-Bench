# X1a / partial feedback

Development diagnostics only. Uniform chance 25%. Mean accuracy gives direct and recall equal weight within Grand. Intervals resample five worlds. No official BNS. Timings include host logging. Adapter counters are cumulative since reset and unverified.

| Model | Exercise | Accuracy % | Signed % | 95% interval | Events | Feedback | Wall s |
| --- | --- | --- | --- | --- | --- | --- | --- |
| random | composition | 24.41 | -0.79 | -2.18 to 0.69 | 5760 | 0 | 0.10 |
| random | adaptation | 25.28 | 0.37 | -0.76 to 1.46 | 5760 | 3965 | 0.12 |
| linear | composition | 25.45 | 0.60 | -0.12 to 1.69 | 5760 | 0 | 0.13 |
| linear | adaptation | 24.25 | -1.00 | -1.78 to -0.25 | 5760 | 3965 | 0.21 |
| lif | composition | 25.45 | 0.60 | -0.12 to 1.69 | 5760 | 0 | 0.20 |
| lif | adaptation | 24.43 | -0.76 | -1.74 to 0.53 | 5760 | 3965 | 0.26 |
| adaptive_lif | composition | 25.45 | 0.60 | -0.12 to 1.69 | 5760 | 0 | 0.23 |
| adaptive_lif | adaptation | 25.00 | 0.00 | -0.72 to 0.69 | 5760 | 3965 | 0.29 |
| mlp | composition | 25.45 | 0.60 | -0.12 to 1.69 | 5760 | 0 | 0.15 |
| mlp | adaptation | 24.57 | -0.58 | -1.64 to 0.67 | 5760 | 3965 | 0.26 |
| recurrent | composition | 25.45 | 0.60 | -0.12 to 1.69 | 5760 | 0 | 0.25 |
| recurrent | adaptation | 24.90 | -0.14 | -1.20 to 0.93 | 5760 | 3965 | 0.33 |
| associative | composition | 25.45 | 0.60 | -0.12 to 1.69 | 5760 | 0 | 0.19 |
| associative | adaptation | 25.43 | 0.58 | -1.55 to 3.03 | 5760 | 3965 | 0.27 |
| local_snn | composition | 25.45 | 0.60 | -0.12 to 1.69 | 5760 | 0 | 0.30 |
| local_snn | adaptation | 25.45 | 0.60 | -0.16 to 1.37 | 5760 | 3965 | 0.39 |
| biophysical | composition | 25.45 | 0.60 | -0.12 to 1.69 | 5760 | 0 | 0.23 |
| biophysical | adaptation | 25.14 | 0.19 | -0.37 to 0.74 | 5760 | 3965 | 0.32 |

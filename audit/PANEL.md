# Audit of the synthetic development panel

The package revision [a0a27a4](../bioneuron_bench/panel.py) is the reviewed implementation. These are local, trusted runs. The checks share the generator and its conventions. They verify ledger consistency and do not attest the public models or certify a competition result.

## Scope and scoring sensitivity

The [calculator](panel_check.py) reconstructed all 6,370 scheduled cells from seven reports. It checked identical streams between controls, order, labels, feedback flags, predicted-class digests, confusion matrices, per-cell metrics, seed schedule and bootstrap estimates. **5,635 were tested and 735 were unsupported**. No failed or omitted cell was silently reassigned a value. Each control has 665 predictive cells on axes 1–19. The efficiency streams and padded-width observations have task metrics only. They cannot establish comparable hardware scores. Neither organization, structural adaptation nor biological equivalence was scored.

For the same 665 binary cells, compare mean balanced accuracy (BA), the diagnostic 1,000 × mean(2 BA − 1) and the draft 1,000 × mean(max(0, 2 BA − 1)). The last column counts individual cells below chance. All models had five paired seeds, with levels averaged equally. No hardware score is available.

| Control | BA | Unclipped excess | Clipped index | Below chance |
|---|---:|---:|---:|---:|
| Random | .5029 | 5.76 | 59.71 | 291 |
| Centroid | .6082 | 216.48 | 387.47 | 178 |
| LIF + centroid | .6068 | 213.63 | 365.32 | 156 |
| Adaptive + centroid | .6091 | 218.26 | 373.93 | 155 |
| MLP | .6462 | 292.45 | 373.43 | 124 |
| Local spike output | .6389 | 277.82 | 342.04 | 98 |
| Passive voltage + centroid | .6108 | 221.62 | 387.22 | 172 |

Clipping can reverse apparent order. For example, MLP has higher BA than centroid, while its clipped index is lower. A floor discards negative deviations but keeps positive deviations. Even random guessing earned a positive clipped index. Retain both figures. No intelligence units or ranking follow.

## Earlier tasks

The centroid audit checked 5,550 context records across five seeds per length. Each context supplied eight training and eight query examples. The last context is excluded from initial-minus-final losses.

| Contexts | Earlier initial | Earlier final | Loss (percentage points) | Newest |
|---|---:|---:|---:|---:|
| 10 | 71.11% | 60.00% | 11.11 | 60% |
| 100 | 56.77% | 54.95% | 1.82 | 80% |
| 1,000 | 52.93% | 52.09% | 0.84 | 40% |

Lower loss coincides with weaker initial acquisition. A learner near chance has little acquired performance to lose. These are many contexts of one synthetic family. Sequences share prefixes and are dependent. This exercise cannot demonstrate general lifelong learning.

## Reproduce

```sh
python -B -m bioneuron_bench.claims --model statistical --out claims-out
python -B -m bioneuron_bench.panel panel-out
python -I -B audit/panel_check.py claims-out panel-out
```

The calculator reviews reported outcomes and arithmetic. It does not attest submissions, verify costs, certify isolation or prove run completeness. Independent replay still requires access to the original code and evidence.

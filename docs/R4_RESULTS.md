# R4 | Independent labels remove the tested counting advantage

[Preregistered design](INDEPENDENT_LABELS.md) · [Source ddf29c7](https://github.com/mhrsdev/BioNeuron-Bench/commit/ddf29c710eb06c5876dcc3dcbd102ebd35d8a3cd) · [All rows and intervals](r4.json) · [Prior negative control](R3_RESULTS.md)

A model that ignored its input and counted prior labels achieved **58.14% raw accuracy** when each shuffled block contained exactly 24 examples of each class. Under independent sampling its raw accuracy fell to **50.07%**. A perceptron trained only on feedback retained **94.09%** on independent labels, compared with 94.12% on the balanced schedule. Both arms constructed observations conditional on the selected label and shared nuisance draws.

## Registered pooled checks

Each of 32 new worlds contains seven levels of 96 scored, feedback-enabled events, giving 21,504 predictions per arm and model. A prediction is scored before releasing its label for learning. Central 95% intervals use 10,000 whole-world bootstrap draws. Differences are computed within world before resampling. All four checks passed at the registered pooled scope.

| Quantity | Estimate (interval) | Criterion |
|---|---:|---|
| Blind accuracy, independent % | 50.07 (49.10, 51.01) | Interval inside 47–53 |
| Blind balanced schedule minus independent, pp | 8.07 (7.18, 8.98) | Lower bound above 0 |
| Perceptron accuracy, independent % | 94.09 (93.90, 94.30) | Lower bound above 80 |
| Perceptron minus blind, independent pp | 44.03 (43.10, 44.99) | Lower bound above 20 |

The perceptron's balanced schedule minus independent difference was 0.03 pp (−0.34, 0.42). This small point estimate cannot establish equivalence for other tasks or models. The empirical independent-label prevalence averaged 50.10% positive and ranged from 38.54% to 64.58% across cells. Every cell contained both labels.

## Level detail

All accuracies are percentages. The first two numeric columns use balanced blocks. The next four use independent labels, with both raw and per-cell balanced accuracy (BA). Gain is the paired raw content advantage in percentage points.

| Level | Block blind | Block perceptron | Independent blind | Blind BA | Independent perceptron | Perceptron BA | Gain pp |
|---|---:|---:|---:|---:|---:|---:|---:|
| All | 58.14 | 94.12 | 50.07 | 52.79 | 94.09 | 94.06 | 44.03 |
| 1 | 58.07 | 98.96 | 49.77 | 52.55 | 98.96 | 98.94 | 49.19 |
| 2 | 58.89 | 98.96 | 49.35 | 51.90 | 98.96 | 98.96 | 49.61 |
| 3 | 58.20 | 98.96 | 50.75 | 53.13 | 98.96 | 98.97 | 48.21 |
| 4 | 57.94 | 98.96 | 49.77 | 52.78 | 98.96 | 98.97 | 49.19 |
| 5 | 58.24 | 98.93 | 49.15 | 52.83 | 98.96 | 98.95 | 49.80 |
| 6 | 58.24 | 97.95 | 49.54 | 52.46 | 97.95 | 97.95 | 48.40 |
| 7 | 57.39 | 66.15 | 52.12 | 53.88 | 65.92 | 65.67 | 13.80 |

Level 7 combines held-out inversion and attenuation. The perceptron reached 65.92% against 52.12% for counting. Neither the raw level-7 content accuracy nor the gain reached the thresholds used for the pooled analysis. The simpler levels dominate the pooled result.

## Recommendation and limits

For fair independent online streams with equal lengths, use **pooled raw accuracy** as the primary observation. Here that equals the mean of cell accuracies. Report realized prevalence, both recalls and per-cell BA as diagnostics. Retain per-level values and resample whole worlds for uncertainty. A counting strategy can favor the eventual minority class because it reacts to the evolving class counts. Per-cell BA then gives extra weight to successful guesses of a class with a smaller realized denominator. In this panel, that changed the same blind predictions from 50.07% raw to 52.79% BA. Only the raw correctness indicator has a guaranteed conditional expectation of 50% given feedback alone under these independent fair labels.

This result applies to one public synthetic online exercise, one count strategy and one linear learner. Naturally imbalanced, nonstationary and temporally dependent streams need a declared target distribution and separate null controls. This check cannot rule out other shortcuts or establish generalization on new axes. No released scoring rule or ranking changes.

## Reproduction

```sh
python -B -m unittest discover -s tests -p "test_iid.py"
python -B -m bioneuron_bench.independent_labels --out r4-local.json
```

CPython 3.12, NumPy 2.2.6. The stored JSON SHA-256 is `a233ec4e89affcc7ea2be1fe3b7b5a05d8a833d7c24b32c18f561cb1551cb7f2`. Tests reproduce the original online generator exactly for 672 observations under its own random stream and verify matching nuisance draws, feedback order and copied inputs. An additional replay reconstructed all 896 prediction digests and confusion matrices. These are open development worlds. No judge credentials or eligibility are implied.

# NEC-D1 • Paired development study

**Rehearsal recovered deliberately erased weights from intact saved traces. Increasing the feedback gain changed reported confidence without changing accuracy.** These are implementation-specific effects in a synthetic protocol. The candidate points are provisional. This panel supplies no official score or evidence for a biological dopamine effect.

The [preregistered design](NEC.md) at c27ac69 preceded [source 7cdc5b2](https://github.com/mhrsdev/BioNeuron-Bench/commit/7cdc5b2f3bd057279745e5261a966edd3e07ce79). See the [guide](NEC_GUIDE.md), [summary](nec-example/summary.json), [world records](nec-example/worlds.json) and [original file hashes](nec-example/manifest.json).

### Whole-trajectory means

Twenty worlds ran under all four conditions. Each arm had 25,400 test decisions, of which 22,529 were solvable. Accuracy includes all solvable decisions including refusals. Percentages below are equal-world means, so they can differ slightly from pooled ratios. Brackets show descriptive 95% bootstrap intervals over worlds.

| Condition | Accuracy % | Solvable coverage % | Accuracy when answered % | Last anchor % | Candidate / 100,000 |
|---|---:|---:|---:|---:|---:|
| A · no intervention | 90.31 | 91.17 | 99.06 | 75 | 68,874 [68,566–69,166] |
| B · rehearsal | 92.25 | 93.11 | 99.08 | 100 | 79,491 [79,256–79,727] |
| C · gain | 90.31 | 91.17 | 99.06 | 75 | 68,879 [68,571–69,171] |
| D · rehearsal and gain | 92.25 | 93.11 | 99.08 | 100 | 79,497 [79,261–79,733] |

The paired rehearsal effect was +1.94 percentage points [1.87, 2.01] and +10,618 candidate points [10,416, 10,874]. Gain alone contributed 0.00 accuracy points in every world and +5.27 candidate points [4.82, 5.71] from Brier calibration. The interaction was 0.00 accuracy points and +0.96 candidate points [0.78, 1.16]. There was no accuracy benefit attributable to the gain intervention.

### Progression without resets

Each world contained 140, 190, 248, 324 and 368 scored decisions in the five stages. Difficulty, label balance and task mix vary. The stage differences alone do not identify a causal effect.

| Condition | Foundation | Load | Interference | Stress | Limit |
|---|---:|---:|---:|---:|---:|
| A and C accuracy % | 96.70 | 96.87 | 96.80 | 83.61 | 85.28 |
| B and D accuracy % | 96.70 | 96.87 | 96.80 | 86.44 | 89.74 |

All arms recalled the original 32 facts perfectly before the forced fault. The stage 4 intervention erased eight primary weights and left a second 256-entry supervised trace intact. Immediately before the fourth rest all arms recalled 24 of 32. After that rest, B and D recovered all eight. A and C recovered none. These outcomes persisted at the final probe. A complete pass over the saved traces is a powerful recovery prior. The experiment did not test loss of both stores or compare equal-cost uninterrupted rehearsal. The worst stage in each condition was stress and the best was load. The late increase of 1.67 or 3.30 percentage points is a descriptive change between different stages. It is separate from the matched probe results.

### Rejection and operating limits

Each arm rejected all 2,871 unresolved trials, comprising 719 underspecified, 743 contradictory, 709 empty-range and 700 unseen facts. The explicit constraint language makes many of these easy to identify. It also rejected all 680 over-budget trials, counted as errors on otherwise solvable inputs. Of 920 costly but affordable compositions, 759 succeeded and 161 were rejected after the memory fault. All 440 integer-range shifts succeeded under the supplied parity rule. Thus perfect detection coexists with a nonzero false rejection rate of 8.83% without rehearsal or 6.89% with rehearsal. See the world records for threshold risk, Brier among responses only and the answered denominators. A confidence score on abstention is not independently elicited.

The raw trace contained 147,440 events (101,600 tests, 27,200 contexts, 16,000 teaching inputs, 2,560 rest ticks and 80 faults). Each rehearsal condition added four 16-tick rest periods totaling 4,096 logical operations per world. Mean total logical work rose from 10,112 to 14,230. The increase exceeds direct rest cost because recovery enabled more downstream computation. The full panel and controls took approximately 7 seconds on a single CPU process. The fixed arm order precludes interpreting small timing differences as speed effects. There were no numerical aborts. No accelerator or energy meter was used.

### Limits on interpretation

Reject-all scored zero. A policy exactly at 50% receives zero in the formula tests, yet the constant-zero control averaged 50.33% accuracy and 1,484 provisional points. Positive chance deviations survive the per-world gate and negative deviations are floored. This finite-sample bias calls for a separately preregistered aggregation study. No correction has been fitted to this sample.

The retention and recovery terms overlap. Their increase between A and B totals about 7,523 of the 10,617 candidate-point difference. Repeated anchor tests also affect cumulative accuracy. The same episodes are deliberately reused, so the point difference is not a measure of independent gains on ten tasks. Before ratification address overlap, compare matched-cost controls and extend independent challenge coverage.

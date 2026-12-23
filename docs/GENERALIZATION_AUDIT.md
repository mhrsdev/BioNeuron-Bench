# Development sensitivity audit of generalization

This diagnostic changes one ingredient at a time outside the frozen benchmark. It does not change a score or recover an unknown implementation. The public generator exposes no numeric control for generalization beyond the level and data seed. The values 0.05, 0.10 and 0.25 are hypotheses with distinct units. The statistical centroid has no tunable learning rate.

## Plan before measurement

Use the released development exercise at d4616e8, all seven levels and the five standard seed indices 0–4. Each cell has 48 labeled support observations and 48 balanced scored queries. Report uncensored accuracy (equal to balanced accuracy), 50% chance and paired changes from the original stream. Test the same fixed statistical centroid, local spiking network, MLP and seeded random control. Predict before feedback. Require exact original prediction digest and accuracy parity with [the prior rows](paired.csv).

The original signal is ±0.65 in coordinates 0–2 on support and ±0.57 in queries. Coordinates 4–7 add ±0.75 on support, then reverse sign on queries. Both receive bounded noise and the same level-dependent modulation. Ignoring noise and modulation, a support direction dotted with a matching query gives 3 × .65 × .57 − 4 × .75² = −1.1385. A classifier using all coordinates can therefore be systematically below chance.

Hold order, noise and level transforms fixed. Nested independent uniform draws for the Bernoulli interventions are seeded per level and index separately from the model and stream.

* Support contamination probability p. Reverse only the signed shortcut contribution on selected support examples, preserving additive noise.
* Query amplitude a. Replace the negative shortcut coefficient −.75 with +a or −a on every query. Inspect each direction separately.
* Feedback probability p. Reveal each selected query label immediately after its prediction. Count actual reveals and retain all queries in the denominator. This is online adaptation, ineligible for direct comparison with the no-feedback task.

Controls remove channels 4–7 entirely or retain only those four, or restore their support association on all queries. As diagnostic prior-aware positive and negative controls, learn polarity from the first support label using the sign of channel 0 or 4, respectively, undoing the known level 7 sign transform on both.

## Identifiability check

Construct an alternative world with byte-identical observations and support labels. Invert only query targets. It represents the other mapping where channels 4–7 remain predictive and 0–2 reverse. The query inputs themselves cannot identify which association survived. Verify complementarity for every original prediction and both sign decoders without using any query feedback. This impossibility applies across the pair under no structural prior. The known public task has a valid structural prior, and clean support admits both decoders. No algorithm can infer from these support labels alone which prior is right for an unspecified shift.

Compute mean accuracy and paired changes over the five seed indices after averaging levels within each index. Use the public 10,000-draw percentile bootstrap for descriptive intervals. This is a small public exercise with repeated streams, not independent population evidence. No scores are promoted.

## Measured development results

The [registered source](../bioneuron_bench/generalization_audit.py) at 74658a3 follows plan ed0263a. Run `python -m bioneuron_bench.generalization_audit --out audit-result.json` from the repository root using one BLAS thread and NumPy 2.2.6. The [paired records](generalization-audit.json) include integer hits out of 48 per cell, prediction hashes over all 96 decisions, per-level means and seed-cluster intervals. All 140 original baseline cells matched the archived prediction digests and accuracies. Each row below aggregates 1,680 query decisions per model. Counts refer to changed examples out of 1,680 support items or revealed labels out of 1,680 queries as applicable.

| Intervention | Count | Centroid % | Local SNN % | MLP % |
|---|---:|---:|---:|---:|
| Original | — | 10.00 | 9.70 | 17.44 |
| Remove shortcut channels | — | 88.57 | 91.49 | 92.56 |
| Shortcut channels alone | — | 14.29 | 14.11 | 14.29 |
| Restore association | — | 85.95 | 88.69 | 91.67 |
| Support reversal .05 | 83 | 9.76 | 15.71 | 33.63 |
| Support reversal .10 | 173 | 10.24 | 33.21 | 64.11 |
| Support reversal .25 | 423 | 57.56 | 76.25 | 90.00 |
| Query coefficient −.05 | — | 90.00 | 91.49 | 89.82 |
| Query coefficient −.10 | — | 90.00 | 91.49 | 88.87 |
| Query coefficient −.25 | — | 90.77 | 90.83 | 77.98 |
| Query coefficient +.05 | — | 89.88 | 91.49 | 90.89 |
| Query coefficient +.10 | — | 89.82 | 91.49 | 91.13 |
| Query coefficient +.25 | — | 87.56 | 91.90 | 91.79 |
| Online feedback .05 | 84 | 11.43 | 21.37 | 25.06 |
| Online feedback .10 | 172 | 12.38 | 40.54 | 35.71 |
| Online feedback .25 | 433 | 14.29 | 66.73 | 63.87 |

The random control scored 50.36% in every condition. Under the original shift the centroid was wrong on every query at levels 1–6, yet correct on 70% at level 7, where the generator also transforms signs. Averages hide this nonmonotonicity. Dropping shortcut channels raised performance across learners. Giving query feedback changes the learning setting and had much less effect on the cumulative centroid than on the other two learners.

Both sign controls fit every support example after one calibration label. The channel 0 decoder got all 1,680 original queries right and the channel 4 decoder missed all 1,680. The twin world exchanged those results. Every model's predictions stayed identical between worlds with complementary accuracies. These are two possible label assignments within a broader family, only one of which is prescribed by the public generator. Report the original as sensitivity to conflicting cues under a predefined invariant. To test discovery of invariance, predeclare multiple training environments that make the nuisance relation vary, then hold out a separate environment. A scalar without its intervention definition cannot identify the mechanism.

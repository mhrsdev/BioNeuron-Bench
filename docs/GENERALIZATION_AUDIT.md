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

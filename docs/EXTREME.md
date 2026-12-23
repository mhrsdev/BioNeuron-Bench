# Extreme development protocol X1

This is a new candidate. All existing releases and results retain their original definitions. No eligibility, official ranking or hidden test is supplied. The first measurement covers four synthetic tracks, five paired worlds, twelve stages and two controls. The proposed BNS contract is [separate](EXTREME_BNS.md). The four-track run cannot yield BNS.

| Level | Name | Operations per query | Intervening updates | Feedback delay |
|---:|---|---:|---:|---:|
|1|Basic|1|10|0|
|2|Elementary|1|10|0|
|3|Intermediate|2|10|1|
|4|Advanced|2|100|1|
|5|Expert|4|100|2|
|6|Complex Temporal|4|100|2|
|7|Dynamic Learning|8|1,000|3|
|8|Long-horizon Memory|8|1,000|3|
|9|Compositional Reasoning|16|1,000|4|
|10|Extreme Generalization|16|10,000|4|
|11|Autonomous Rule Discovery|32|10,000|5|
|12|Frontier|32|100,000|5|

These are load settings. No monotonic empirical difficulty, generality or autonomy is assumed. A program of 32 sequential operations on four states is reducible to one of 24 permutations. Depth measures instruction count, with no claim of 32 independent reasoning steps. Other dimensions such as distinct variables and tasks need separate controls.

## Observation and clocks

Supply a copied read-only int16 vector of length 40 to predict, obtain an integer 0–3, score if applicable, then release due feedback. Reset with (model_seed,40,4) at the start of a stream. On update call learn(original_tick,copy_of_original_observation,label). Ticks start at zero and include unscored writes. Never supply release status, phase, gate, label of an unobserved trial, world seeds or target during prediction. A label scheduled past the end of a reset stream is withheld. No state flush between consecutive Grand stages, including outstanding releases.

Each observation is [kind, address, value, depth, replica, replica, noise, noise, operations…]. Kind 0 writes to a slot in 0–255. Kind 1 recalls its latest write. Kind 2 uses a supplied value. Recall hides value and replicas with −1. Take the majority of value and replicas otherwise. Two nuisance entries have uniform integer values from −16 through 16. Operations are padded on the right with −1. Writes have depth zero. The four operations applied from left to right are increment modulo 4, reflection 3−x, swap 0 with 1, swap 1 with 2. Independent uniform latent values precede programs independent of these values. Therefore raw chance is .25. There is no quota or final class balancing. The terminal composition is the answer before any hidden offset.

- Composition. 96 direct programs, no feedback. One symbol suffices at depth one. At greater depths, ignoring subsequent operations can change answers. Test order sensitivity with noncommuting examples. Repeated programs are possible.
- Memory. Choose ten distinct random addresses. Write ten independent items there, then fill every intervening step with another random write outside those addresses. Probe the ten addresses in their original order with fresh programs. For delay D use D−9 distractor writes, so each probe follows exactly D intervening events. There are D+11 observations, ten scored. No feedback. The ten target slots and their values are never shown separately to the adapter. A FIFO is a possible shortcut. Report this as a delay exercise with distraction, not a random access capacity estimate.
- Adaptation. 96 direct programs, add a hidden mod-four offset sampled uniformly initially, then uniformly from the three other values after every 24 direct calls. Supply direct feedback independently with probability .7 after the specified delay. The reference learner estimates the offset from the most recently released example. There are inevitable causal errors around switches.
- Grand. One lifetime per world spanning all levels. Within a level use 48 direct adaptation trials, a complete memory stream, then 48 further direct trials. Draw each level's initial offset anew. Retain the second offset throughout the intervening memory block. Recall has no feedback. Release pending direct feedback even during writes. For 25% of nonrecall events in expectation, change exactly one randomly selected replica (including the original) by a uniform nonzero mod-four increment. This is a redundant-channel fault with noise, without adversarial damage. Report direct and recall accuracy separately and use their equal mean for this track. A model must actually consume every write.

Use public world IDs 0–4 with NumPy default_rng([28451,world,level,track index]) in the listed track order. Separate model seeds are 571, 3421, 7613, 12457, 18313. They never seed data generation. The trusted Python runner has no sandbox. No secret evaluation material may be used. A deployment must independently isolate generator, adapter, active seed materials and scorer.

## Controls, cost and analysis

Each reference runs unmodified across all tracks. Blind predicts the least frequent previously released class with ties to low index. Structured is a constructive positive control with hardwired program semantics, explicit 256-slot array and a one-offset estimate, initially zero. No task or seed access. This is prior knowledge and auxiliary storage. It cannot certify discovery or learned memory. Require perfect structured composition and memory and identical measured input/feedback schedule hashes across controls before accepting the panel. Keep all other results, including negatives, without retuning. Restrict to 10 million observations per adapter, bounded arrays, no network, no tracking future labels in the model. Log resource declarations separately from host measurements.

Measure pooled accuracy within each cell, confusion matrix, prevalence, signed excess (p−.25)/.75, query accuracy by successive quarters, actual events, feedback count, wall time, prediction and update time, latency quantiles, host memory and unsupported measures as null. No spike or energy inference from software timing. Log scored decisions with global tick, release tick or null and input hash. Include the entire unscored input schedule in the cell hash. Use equal weight across levels and tracks within each world. Report signed excess without clipping and bootstrap central 95% intervals via 10,000 resamples of five paired whole worlds using seed 271828. The four-track diagnostic is not a Cognitive score. Individual levels, particularly ten-query memory cells, are noisy. No post hoc exclusions or claims based on overlapping intervals.

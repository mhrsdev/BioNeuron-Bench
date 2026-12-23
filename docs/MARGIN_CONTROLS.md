# MC1 • Independent margin-based controls

Public development only. Source of the learning rule is [Crammer et al., Online Passive-Aggressive Algorithms, JMLR 2006, Section 3](https://jmlr.org/papers/volume7/crammer06a/crammer06a.pdf). Use uncapped binary hard-margin projection with no fitted step size. Let y be −1 or +1. Starting from zero weights predict 1 for positive dot product, otherwise 0. Upon eligible feedback add yφ max(0,1−y w·φ) / ‖φ‖². Never predict on a future vector or call the learner with an unavailable label.

Representations, fixed before measurement:

* Linear. φ is x augmented by a constant 1.
* Quadratic. Flatten the full outer product of that augmented vector with itself. Its dot product is (1+x·z)². Keep both off-diagonal entries and all diagonal entries. This is deliberately redundant and makes the kernel identity exact up to float64 rounding.
* History. Append preceding inputs at lags 1, 2, 4, 8, 16, 32, 64, 128 to the linear representation, using zero padding. Advance on every observation once, independently of feedback. This tapped-delay baseline receives no phase, task or event type. Trace and test storage growth. Report linear controls as history ablations.

Run 19 original development axes × 7 levels × 20 public indices. Use seed_pair and preserve existing feedback after prediction and scoring. Compare the three projections under true supervision, no learning and an independent fair binary teacher at the original update instants (default_rng([51372,data_seed])). No counterfactual uses later labels. Include the released incremental centroid with its standard training. Known quota artifacts limit interpretation, particularly under feedback after a scored position.

Publish hit counts and denominators for all conditions. Report mean raw and signed 2×accuracy−1 intervals for each level over all 20 public indices, paired changes against centroid, arithmetic means over axes and levels, and saturation at exact 100% across all 20 indices. Use the public bootstrap routine. Report CPU wall time and logical buffer bytes. Use one numerical thread. No accelerator or energy estimate. Preserve unsuccessful results. This diagnostic neither changes existing scores nor supplies a new aggregate score.

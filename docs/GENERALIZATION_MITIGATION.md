# MIT1 • a paired multi-environment development exercise

**Preregister before measurement.** This separate research candidate addresses the [single-environment ambiguity](GENERALIZATION_AUDIT.md). No released generator or score changes. Both arms give 96 labeled examples followed by 48 queries with no feedback. Evaluate levels 1–7 and seed indices 0–4 from the public generalization task. Use the original 48 support examples and queries plus 48 independent support examples from data seed SeedSequence([8233,level,index]) aligned to the same label convention. Models receive observations and individual support feedback. Environment boundaries and role assignments are withheld.

* Repeated association. Preserve the association in the second support environment. Score identical predictions against original and inverted query labelings separately.
* Varied association. For original test labels reverse only the shortcut contribution in support environment two (channels 4–7). For inverted test labels reverse channels 0–2 there instead. Preserve noise, order, modulation and support labels. All four arms have identical query observations.
* Permute channels 0–8 once per cell with default_rng([8234,level,index]), shared across arms. Models receive no permutation, stream seed or channel roles.
* A transparent learner tests each candidate channel's sign and its complement against every support label. It retains exact fits and votes on queries, breaking ties toward zero. It uses the known level 7 sign transform via channel 12 and the level. This is a format prior. Compare a statistical centroid and a seeded random control on the same permuted inputs with unmodified public interfaces and no sign correction.
* Compare raw accuracy and change from repeated to varied for each labeling and the equal mixture. Average levels within each seed index. Use the public percentile bootstrap on five paired indices. Record surviving sign counts and prediction hashes. Require equal repeated predictions across labelings and check query label inversion. No tuning or claim outside this bounded noiseless-sign family.

## Results under equal exposure

[Source](../bioneuron_bench/generalization_mitigation.py) and plan frozen at 14e0f2f. Reproduce with `python -m bioneuron_bench.generalization_mitigation --out mit1.json`. [All 420 cells](generalization-mitigation.json) record 48 scored decisions each. Original and inverted use the same query inputs, so their average is paired, with five seed clusters. Entries are percentages. Brackets show descriptive paired 95% bootstrap intervals for percentage-point changes.

| Learner | Query labels | Repeated | Varied | Change |
|---|---|---:|---:|---:|
| Exact sign agreement | Original | 0 | 100 | +100 |
| Exact sign agreement | Inverted | 100 | 100 | 0 |
| Exact sign agreement | Equal mixture | 50 | 100 | +50 [50, 50] |
| Centroid | Original | 10.18 | 87.14 | +76.96 [72.80, 81.43] |
| Centroid | Inverted | 89.82 | 85.71 | −4.11 [−6.85, −1.37] |
| Centroid | Equal mixture | 50 | 86.43 | +36.43 [35.71, 37.86] |
| Random | Original | 51.67 | 51.67 | 0 |
| Random | Inverted | 48.33 | 48.33 | 0 |
| Random | Equal mixture | 50 | 50 | 0 [0, 0] |

Every repeated-support cell retained seven sign hypotheses. Four agreed on the wrong original query label and outvoted three. Varied support reduced the candidates to three or four respectively in every cell. This identifies the invariant group within this family. The centroid improved on average but lost accuracy on the alternative labeling. Report both directions. More challenging variants would need independent evaluation with imperfect sign reliability and unknown transforms before adoption. This development exercise gives a constructive ceiling, without establishing general transfer or official eligibility.

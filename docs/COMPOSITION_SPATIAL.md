# CS1 • Composition and spatial controls

A public development diagnostic outside all released scores. Use seed_pair(axis, level, index) for indices 0–19 on all seven levels of generalization, reversal, adaptability and spatial. Report accuracy, signed excess 2×accuracy−1, paired changes and descriptive 95% percentile intervals over 20 seed indices using the public interval function. Calibrate centroid (standard and frozen after support), MLP, local spiking network and seeded random. No official scores.

## Composition

Alpha level 7 multiplies the first nine coordinates by −1 for flag f and .5 for g. All query flags are (1,1). Simultaneous reversal of label association can cancel in observed coordinates. Diagnose the first support example at (0,0) as a polarity anchor for raw sign and inverse-aligned sign at coordinate 0 and, for generalization, 4. This prior-aware diagnostic receives no query feedback.

Only on level 7, undo the original transform and assign support combinations (0,0), (1,0), (0,1) with eight of each class per combination by randomized assignment within class, reserving (1,1) for queries. Use a balanced original-sign arm and a second arm changing f to a circular roll by three among the first nine coordinates. Keep g as half gain. Preserve order, semantic inputs, labels and feedback. Validate inverse recovery and class counts. Add centroid with public inverse alignment to separate geometric from semantic change. Other levels keep identical streams. Reversal and adaptability give immediate query feedback on their prebalanced public stream. Previous labels can inform remaining quotas, limiting online conclusions.

## Spatial hypotheses

Compare the original 3×3 pair, wrapped 3×3 horizontal versus vertical and a 4×4 toroidal diagonal task. Generate three strata per phase. Each has one common background with the same public level noise radius and two arms per placement. Wrapped 3×3 uses each origin once per stratum and both orientations (27/class per phase, three extra per class to force exact location balance). The 4×4 version uses two columns of one parity as origins and all four rows, alternating parity across strata. Each 2×2 toroidal rectangle yields both diagonals as matched observations. There are 24 examples per class per phase. Transform both new tasks with the same three support flag strata and reserved query combination at level 7 (f shifts rows and g halves amplitude). Use the original level 5 modulation by stratum parity and level 6 query attenuation. No phase marker. Reserve two final flags for 4×4, giving 18 rather than 16 entries. These are design comparisons with differing encodings.

Require identical per-coordinate empirical distributions between query labels in each new arm. For the diagonal task require identical joint row and column projections after recovering two active sites, bounding boxes and wrap indicators. Confirm equal marker distributions. Diagnose held-query separability with the best single thresholded coordinate and bounding-box classifier chosen on queries as upper diagnostic controls only. Also score an actual support-only pixel lookup (one strongest coordinate, ties lowest index), and a prior-aware relation decoder calibrated by one support label without a query label. Retain a weak prior in the sign and geometry controls explicitly. Report saturation. Exact duplicates from some backgrounds, symmetry and known transforms limit transfer claims. No causal or biological credit.

Use generator-local randomness keyed by the corresponding public data seed and fixed namespaces. Include raw hits, intervals and cross-checks. No tuning. Labeled teaching ends before evaluation except in the declared immediate-feedback arms.

## Observed results

[CS1 source](../bioneuron_bench/composition_spatial.py) was frozen at 32f988f after plan e0a9495. Reproduce with `python -m bioneuron_bench.composition_spatial --out cs1.json` under one BLAS thread. [All cells](composition-spatial.json) include integer hits and per-level signed intervals across 20 paired indices. Table entries are percentages. The frozen centroid gets no query feedback. “Aligned” undoes the public transform then follows standard feedback.

| Level 7 task | Encoding | Centroid | Frozen | Aligned | MLP | Local SNN |
|---|---|---:|---:|---:|---:|---:|
| Generalization | Original | 75.5 | 75.5 | 0 | 49.4 | 64.2 |
| Generalization | Balanced sign | 100 | 100 | 0 | 50.4 | 67.6 |
| Generalization | Balanced roll | 0 | 0 | 0 | 17.5 | 7.3 |
| Reversal | Original | 98.3 | 92.2 | 0 | 86.7 | 50.8 |
| Reversal | Balanced sign | 100 | 100 | 0 | 87.1 | 51.2 |
| Reversal | Balanced roll | 23.6 | 0 | 0 | 52.7 | 48.6 |
| Adaptability | Original | 93.0 | 84.8 | 0.4 | 81.4 | 50.4 |
| Adaptability | Balanced sign | 97.5 | 100 | 0 | 82.2 | 51.2 |
| Adaptability | Balanced roll | 36.7 | 0 | 0 | 47.6 | 49.4 |

In both sign arms the original shortcut at coordinate 4 on generalization and coordinate 0 on reversal and adaptability yielded 100% raw and 0% inverse-aligned. The extra sign change cancels the semantic reversal. Balancing alone preserves this issue. The roll leaves a different shortcut. Raw coordinate 4 receives the invariant coordinate 1 in generalization, still giving 100%. **Do not adopt the roll as a general fix.** Compare semantic reversal under an independently held nuisance transformation that cannot route any invariant channel to a shortcut location and audit coordinates again.

| Spatial, equal level means | Centroid | Support pixel | Pixel upper | Box upper | One-label relation |
|---|---:|---:|---:|---:|---:|
| Original | 68.42 | 62.74 | 69.17 | 100 | 100 |
| Wrapped | 50.05 | 50 | 50 | 100 | 100 |
| Diagonal | 50.07 | 50 | 50 | 50 | 100 |

Wrapping corrects the position marginal while leaving axis-aligned orientation readable from the box. Diagonal pairing controls both measured shortcuts. The relation control uses the two largest recovered sites and modular direction. It supplies a constructive solution with a strong geometric prior. The upper controls fit query labels retrospectively. They do not represent causal learning. These limited checks leave other shortcuts possible. Repeated backgrounds and dimensions differ between arms. Keep the diagonal scheme a candidate pending new, disjoint geometry and generalization tests.

# R1 | Reading the diagnostics

[Prospective design](RESEARCH_NEXT.md) · [Implementation 2f49e9d](https://github.com/mhrsdev/BioNeuron-Bench/commit/2f49e9d) · [Raw predictions, labels and effects](r1.json)

Run `python -m bioneuron_bench.next_world --out r1-local.json` from the research checkout with a single BLAS thread. Public development data only. All seven adapters ran on five paired worlds, two similarity conditions, two views and both feedback conditions. All 280 rows completed. These results do not change any released score.

The predeclared primary difference is near minus far after teaching, averaged across both views within world, then averaged across worlds. Columns through rotated far are raw earlier-item recall percentages. The final column gives percentage points and paired whole-world 95% intervals. Cold and no-feedback controls average the four similarity × view conditions. A fresh clone probes the same earlier items. A random policy can differ between these controls because processing examples advances its RNG.

| Model | Cold | No labels | Direct near | Direct far | Rotated near | Rotated far | Difference pp (95% interval) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Random | 49.69 | 45.94 | 45.94 | 45.94 | 45.94 | 45.94 | 0.00 (0.00 to 0.00) |
| Statistical | 51.88 | 51.88 | 61.88 | 62.81 | 61.88 | 62.81 | −0.94 (−4.69 to 1.88) |
| LIF | 51.88 | 51.88 | 51.88 | 51.88 | 68.91 | 67.97 | +0.47 (−0.63 to 1.88) |
| Adaptive | 51.88 | 51.88 | 51.88 | 51.88 | 70.00 | 69.69 | +0.16 (−0.86 to 1.17) |
| MLP | 49.22 | 49.22 | 57.66 | 57.66 | 56.88 | 54.38 | +1.25 (−0.70 to 3.13) |
| Local spiking | 51.88 | 51.88 | 51.88 | 51.88 | 51.88 | 51.88 | 0.00 (0.00 to 0.00) |
| Passive | 51.88 | 51.88 | 61.88 | 62.81 | 66.41 | 65.94 | −0.23 (−2.97 to 1.80) |

Every paired interval contains zero. With five independent worlds these data cannot distinguish weak interference from sampling variation. There is a substantial representation effect. In the direct view, the largest possible positive input for a rate channel is 1/√31. After twelve integration steps starting from zero its voltage is bounded by (1−0.84¹²)/(0.16√31), below the unit firing threshold. The direct-view LIF codes are therefore silent. Rotation preserves pairwise distances but redistributes individual coordinate amplitudes. The comparison exposes an encoder limitation. No threshold was retuned.

Uniform guessing has expected signed excess zero. For instance, a raw 45.94% random result has negative signed excess about −0.081, which is retained. The same decision occurs in each view of a world for the random control because of paired initialization. Do not treat these copies as independent.

The role checks verify bitwise and whole-word parity balance. They cannot guarantee absence of more elaborate leakage. The adapter interface is a trusted development tool. Only a separately isolated judge could enforce that a participant cannot inspect evaluator state.

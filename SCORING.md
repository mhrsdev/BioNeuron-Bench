# Scoring and non-award policy

The [frozen draft equations](docs/SCORING.md) are the normative source for the four independent 0–1000 scales. [KAR](docs/KAR.md) is an additional independent index. There is no overall score or global winner. Contract [d44b41c](https://github.com/mhrsdev/BioNeuron-Bench/commit/d44b41c) predates the reference runs. No stable version has been ratified.

| Scale | Raw observations and direction | Baseline and maximum | Aggregation |
|---|---|---|---|
| Cognitive | Per-class recall, balanced accuracy and direct mechanism observations, higher is better | Uniform guess 1/K, perfect classification 1. No chance model for an unaudited mechanism | Equal-weight cells, levels and seeds. Organization and connectivity evidence are mandatory |
| Biological | Pooled spike-event F1 higher, voltage RMSE in mV lower | Silence has no chance entitlement. Identical active traces yield 1 and 0 mV | Equal event and voltage weights per independent specimen, then equal specimen means |
| Efficiency | Median prediction and update ms, model bytes, active arithmetic operations per example, lower is better | Reference cost anchors fixed before measurement. 1000 is the limiting ideal at perfect quality and zero cost | Geometric mean penalty times chance-corrected quality per cell, then equal levels and seeds |
| Scalability | Throughput examples/s higher, state bytes lower, preserved quality higher | Base width 16. No penalty for unchanged throughput and size. Perfect retained quality yields at most 1000 | Equal higher widths, levels and seeds |
| KAR | Exact binary task accuracy and presentation efficiency, higher is better | Chance .5, ideal index 1000. The exact external-memory control can fall short on repeated presentations | Eight explicit weights, equal stages, equal worlds |

The resource profiles use the same chance-adjusted predictions as the cognitive classifier. There is no universal hardware null. The [reference controls](docs/BASELINES.md) provide matched comparison points. Reference numbers are never tuning targets. Bootstrap paired whole seeds for synthetic exercises or whole subjects for real data, preserving all their measurements together. Use at least five independent units and 10,000 draws, central 95% percentile intervals with NumPy seed 271828. Do not replace a failed seed or count a second run on one subject as an independent subject.

## Replay calculator

Run the [synthetic arithmetic fixture](docs/arithmetic.json) with the package installed.

```sh
python -m bioneuron_bench.evidence docs/arithmetic.json
```

Expected arithmetic is 750 for a uniform .75 cognitive grid, 500 for perfect quality at all four cost anchors, 500 for half throughput and double state, and 1000 for identical active traces. The fixture toggles evidence flags solely to exercise the equations. It contains artificial input and no measurements of a living cell. The example can never qualify for a leaderboard.

The [Python calculators](bioneuron_bench/science.py) accept validated units. For cognitive, supply a complete 21 × 7 matrix of normalized evidence **per seed**. The last two rows require independently justified measurement instruments, which this release does not yet standardize. For efficiency and scaling, evaluate one cell per level and applicable width. For biological, pass every aligned sweep of one specimen. Average the resulting complete schedules as declared above. The experiment runner refuses to fill these scores from self-reported quantities. A participant setting flags in JSON confers no eligibility.

## Interpretation and failures

- Valid observations retain raw rates and units. The draft gives equal weight to tied numeric results and makes no tie-breaking award. Internal prediction ties follow the [model policy](docs/BASELINES.md).
- Missing measurements are null. Unsupported capabilities have no score. Omitted tasks remain untested. Report all of them separately from zero.
- Malformed, incomplete, late or nonfinite responses fail a scheduled run. Do not average surviving cells as a full result. A rule violation makes an entry ineligible regardless of its measured score. Record the grounds using the review process in [Rules](RULES.md).
- The public [development board](docs/DRAFT.md) demonstrates the positive null bias from per-cell clipping. The proposed change for a subsequent version is to clip only after averaging signed gains. It has not been applied to this version.
- Every release here is a development draft. Only an independent judge controlling inputs, evidence, failed runs and immutable scoring could confer official standing.

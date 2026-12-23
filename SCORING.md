# Scoring and evidence checks

**No official points or leaderboard are available.** Distinguish three separate questions before choosing a command.

| Question | Tool | Interpretation |
|---|---|---|
| How did my model behave? | [Extreme X1a](QUICKSTART.md) | Public model exercise. Four-class signed quality is (4 × phase-mean accuracy − 1) / 3. Inspect raw accuracy, phase details and feedback access. |
| Can a closed development panel be checked? | [Admission checker](bioneuron_bench/admission.py) | Paired summaries across worlds, subject to the witness and scope rules. No official score. |
| Is the proposed arithmetic reproducible? | [BNS13-D1](docs/BNS13_PROTOCOL.md) | Requires a fixed reference, a precommit, submission and independent review. A synthetic fixture demonstrates format only. |

## BNS13-D1 candidate

The [allocation and endpoint definitions](docs/BNS13_PROTOCOL.md) cover **13 categories and 37 endpoints**. Every endpoint requires 12 levels and five paired replicates. This gives 2,220 distinct rows for one declared class. Missing evidence yields a null aggregate. A complete measured zero in one category forces a numeric zero. Review coverage, individual domains, signed effects and failures even when the candidate looks strong.

For a classification cell with accuracy p over k choices, compute q = (k p − 1)/(k − 1). Preserve negative results. Discount positive quality for measured costs where required. Physical endpoints have their own definitions. Average signed values within categories before clipping each category to [0,1]. Multiply each clipped value by its assigned points and add these contributions. The proposed candidate equals the smaller of this sum and **200,000 times the lowest clipped category**. This cap can suppress real gains in other categories. Five paired replicate groups give descriptive uncertainty only. Report one declared class and match hardware, prior training, exposure and auxiliary resources.

### Verify a local fixture

```sh
python -B -m bioneuron_bench.bns13_report reference reference.json
python -B -m bioneuron_bench.bns13_report fixture sample
python -B -m bioneuron_bench.bns13_report verify sample --precommit sample/precommit.json --review sample/review.json
python -B -m bioneuron_bench.bns13_report export replay --submission sample/submission.json --precommit sample/precommit.json --review sample/review.json
```

Each export contains `submission.json`, `result.json`, `result.csv`, `result.md` and `index.html`. The fixture also includes synthetic review, precommit and sensitivity files. Compare against the [archived synthetic example](docs/bns13/sample/result.md). For independent verification the reviewer must control the trusted inputs separately. Text fields and checksums alone cannot prove the experiments occurred. [Input schemas and coverage rules](docs/BNS13_GUIDE.md) explain the boundary.

### Check closed evidence

```sh
python -B -m bioneuron_bench.admission panel.json --witness witness.json
```

Supply a panel of 20 to 10,000 independent worlds per registered level under the [closed-evidence contract](docs/ADMISSION.md). Include the model, baseline, no-learning and shuffled-feedback controls plus required permutations. Provide separately reviewed inputs. This command does not accept an Extreme report, a BNS fixture or a legacy submission as a substitute. An invalid or incomplete bundle must fail. The RC rejects `--official`.

## Legacy alpha scoring and non-award policy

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

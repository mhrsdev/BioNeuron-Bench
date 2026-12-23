# GI2 · Unseen combinations of nonlinear cues

Public toy development exercise after [GI1](EXTREME_GI1.md). No released benchmark changes, rankings or official scores. The question is whether a learner can distinguish **which interaction matters** before receiving evidence of a semantic reversal. One fixed eight-channel setting and 20 independent public worlds. There is no curriculum or claim about larger dimensions.

## Registration

Use NumPy default_rng([536123,index]) for indices 0–19. Randomly permute visible coordinates once per world. Define hidden binary products P = x0 x1, Q = x2 x3, R = x4 x5 and T = x4 x6 x7 on the original coordinates. Two possible target functions are P XOR R XOR x6 XOR x7 XOR bias, and the same expression substituting Q for P. Bias is a uniform bit shared across both roles in a world. Learners receive only permuted eight-bit observations and authorized support or delayed labels. No role, subset, cube indicator, bias, world, seed, program or explicit context metadata. Phase boundaries are known.

* Use all 35 inputs of weight ≤2 with P=Q, plus 37 higher-weight P=Q inputs with T=0 including 11110000, as common support. Append either two additional high-weight P=Q, T=0 observations (ambiguous) or the missing two weight-two inputs (identified). Shuffle with one shared order. Each condition has 74 unique labeled examples and differs at just two positions. All fits are support-only, followed by frozen predictions and a separately simulated causal adaptation layer.
* Draw without replacement from remaining inputs outside **both** supports. In each P=Q and P≠Q stratum use 56 with T=0 and eight with T=1. Shuffle all 128 once per world. Subset quotas apply to input designs, never labels. Report actual label counts. Cross hidden role with a query-only label flip bit on the same observations. Also evaluate the frozen quadratic solution against the alternative scoring rule XOR T without releasing those alternative labels.
* Within the complete 37-term quadratic Boolean family (intercept, eight bits, all 28 distinct pair products), require 36 and 37 independent support constraints respectively. The algebraic control solves exact binary equations with free coefficients zero. Require exact support interpolation. Compare generic classifiers with no channel prior: ordinary linear and all-pairs ridge on signed labels, unscaled binary features including intercept, unit penalty on every coefficient, scores >1e−10 predict one. Use Hamming nearest neighbor with first observed tie winner. A support-majority predictor breaks ties to zero. Include a last-released-label baseline initialized from the last support label.
* For each content control keep frozen predictions and separately add a single residual bit by XOR, zero initially. After scoring tick t, if selected, release the label of tick t−3 and replace the bit by its difference from the corresponding **frozen** prediction. Select each source tick independently with probability .5 using a shared mask, omitting out-of-window releases. The last-label control uses the same deliveries. No updates from query labels to the underlying fits. No free oracle choosing the right role.
* Primary endpoint: identified minus ambiguous frozen quadratic accuracy on unflipped P≠Q. Require exact 100% vs paired 50% there, and 100% on both P=Q. Require identical ambiguous support histories and frozen decisions across roles. Require exactly 50% across flips prior to first delivery for every adaptive learner, and perfect post-delivery adaptation of the identified exact solver. Require 50% across the base and alternative labelings on T=1 for the same frozen decisions. A violation blocks the construction claim. Report overall and stratum hit counts, their denominators, signed excess 2a−1, paired raw effects, 95% percentile intervals using 10,000 world resamples. No selection by outcome.
* One run after source lock, one numerical thread and 120 s. Wall time and sampled host RSS only, with energy, device and physical work unavailable. Off-panel tests first. Restrict inference to this transparent Boolean task, whose declared family is an important prior.

## Measured result

[Source lock](https://github.com/mhrsdev/BioNeuron-Bench/commit/f1af869433e55403ad9536848c9d7cf648bba0d9) after registration 3f5c33b1. All five off-panel tests and all construction checks passed. Each support condition and flip has 5,120 paired query positions across 20 worlds × two roles × 128 probes. Those reuses are **not** independent samples. The target functions differ at exactly 2,560 positions.

**Two replacement examples made the planted rule identifiable within the declared family.** On disagreement probes without reversal the paired quadratic contrast was +50 percentage points [50, 50]. The interval collapses by design. The same examples did much less for standard predictors. Reported percentages below are for frozen support fits before reversal.

| Fit | Ambiguous, disagreement | Identified, disagreement [95%] | Identified, all probes |
|---|---:|---:|---:|
| Quadratic Boolean | 50.00 | 100.00 [100, 100] | 100.00 |
| Linear ridge | 50.00 | 48.91 [47.54, 50.23] | 45.21 |
| Pair-feature ridge | 50.00 | 54.38 [52.19, 56.45] | 54.77 |
| Nearest neighbor | 50.00 | 50.39 [49.80, 50.98] | 48.91 |
| Support majority | 50.00 | 50.00 [50, 50] | 49.14 |

The ambiguous Boolean solution still scored **75% overall** since both roles agree on half the probes. That overall number alone conceals a chance result exactly where identifying the role matters. In the identified condition, on T=1, the frozen quadratic solution scored 640/640 against the planted target and 0/640 against the equally support-consistent cubic alternative. Pairing the two yields 50%. The support-one counts were 1,494 and 1,480 out of 2,960 respectively for ambiguous and identified conditions. Before reversal, 2,564 of 5,120 probe labels were one, including 1,280 of 2,560 disagreement probes. Flipping reverses these counts.

Delayed correction answers a different question. Of 2,560 underlying probe ticks, the shared mask selected 1,295 and 1,263 delivered within the stream. On flipped identified streams the quadratic control missed all 206 paired probes up to and including first delivery. With a stored residual bit it got all 4,914 later probes right, or 95.98% over the entire stream. Frozen predictions alone scored zero under this reversal. Across both flip alternatives every learner was at 50% before the first release. After first delivery the delayed quadratic control averaged 74.46% in ambiguous worlds and delayed pair ridge averaged 51.08% in identified worlds, giving each world equal weight. A high delayed total cannot replace a test of cue identification before teaching.

The one-thread run measured 0.69 s before file serialization, with maximum sampled RSS 37,761,024 bytes. It does not measure isolated inference latency, physical operations or energy. All outcomes remain development diagnostics.

### Interpretation checks

The solvability check uses Boolean arithmetic. The value at all zeros fixes the intercept. Evaluating singleton inputs then fixes all eight linear coefficients. Each weight-two input identifies another pair coefficient. In ambiguous support only the P and Q coefficients remain unknown after the 35 low-weight rows. The shared four-active input fixes their XOR. The remaining examples cannot separate them because P equals Q throughout that support. This leaves exactly two quadratic solutions. The two replacements in the identified condition separate them. This argument holds under any common permutation of the eight coordinates.

The same observations do not identify a general Boolean function. T vanishes on every training row in both conditions. A target and its XOR with T therefore agree on support but disagree on all designated cubic probes. No observation-only learner can distinguish those two worlds before additional evidence. The 50% paired accuracy on these probes is a logical impossibility control. It is not a performance floor for generic learners on the original labels.

Both fits and adaptation have explicit priors. The quadratic reference learns all coefficients from support, while the ridge controls fit real-valued decision surfaces. Providing products to ridge does not grant Boolean composition. Frozen predictions are vectorized over the query matrix, with pointwise inference and no use of query statistics. A prefix test checks this distinction. The feedback layer assumes a single common correction bit and no later changes. Its success under this design cannot establish general reversal learning.

### Reproduction and receipt layout

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B -m unittest discover -s tests -p test_nonlinear_transfer.py
python -B -m bioneuron_bench.nonlinear_transfer gi2-replay.json
```

Read [the receipt](extreme-demo/gi2.json) at `records[world].conditions[condition].roles[role].shifts[flip].hits[subset][learner]`. Denominators are `records[world].sizes[subset]`, with label-one counts in the parallel `ones` vector. Subsets overlap. The before interval includes the first tick with a delivery because scoring precedes delivery. `summary.signed[condition][flip][subset][learner]` contains signed intervals, with accuracy = (1 + signed excess)/2. Average roles inside world, then weight worlds equally even where the first delivery tick varies. `summary.primary` reports raw difference units. Recorded per-world hashes bind inputs, release masks, teaching labels, target streams and decisions. Whole-run file hashes vary with timings and memory.

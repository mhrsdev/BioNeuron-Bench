# CO1 • Does additional computation improve a decision?

**Development experiment only.** No hardware frequency changes, biological claims, benchmark scores or official eligibility. This tests sequential evidence integration with a hand-specified stopping policy. Extra work consumes additional independent observations of a fixed example. It does not establish improvement from repeating arithmetic on an unchanged input.

## Registered design

NumPy default_rng([24106, index]), index 0–4. For each world draw 2,048 independent binary labels via integers(2), then independent difficulty by random() < .5 (hard), then 40 independent uniform draws per item. Each observation is the label encoded ±1 with probability .9 on easy items or .58 on hard items, otherwise its opposite. Each mode uses the same observations in order, one at a time. No difficulty, reliability, labels, stream seed, future observations or feedback reach the accumulator. Report realized class and difficulty counts. A binary tie predicts zero. Chance 50%.

Every request starts with evidence sum zero. Eco, Normal, Boost, Turbo and Extreme integrate exactly 1, 4, 8, 20 and 40 observations, respectively (25%, 100%, 200%, 500%, 1000% of the reference budget). Adaptive integrates until absolute sum reaches 4 or the 40-step cap. One extra control uses the same sequence of adaptive counts rotated by one item within each world (previous item, wrapping at the boundary). It is an offline comparator. Each assigned budget is independent of that item's input in this iid design. It uses no query labels. Total observations and additions must match exactly within each world. It cannot be claimed as an online policy. Count schedule preparation separately, including the adaptive pilot used to construct it. No tuning.

Rotate the order of the six modes by world index, appending the control last. Warm up on constant artificial inputs outside evaluation. Use a single CPU process and one BLAS thread. No accelerator or meter required. No learned weights. Restoring the temporary request limit to 4 in a finally block must never refund accumulated work. Reject invalid limits. Test interruption and recovery with an injected cancellation. No resumable mid-request state or energy guarantee.

## Accounting and acceptance

One evidence step counts one signed-byte read and one addition. Charge one absolute value and one threshold comparison for each adaptive step, plus one final prediction comparison per item in all modes. State these as algorithmic counts, excluding loop control, accounting instrumentation, host interpreter work and array indexing. Record actual per-item temporary limits, step counts, outputs, correctness and wall nanoseconds compactly. Report aggregate and easy/hard accuracy, mean steps, prediction flips and net gains versus Normal, correct per 1,000 additions, paired adaptive minus yoked differences with public bootstrap intervals over worlds, per-world range and timing including dispatch and budget restoration. Separate generation, warmup, inference, pilot reuse and scheduling times. Report p50/95/99, fixed input storage, sampled RSS, VRAM and energy unavailable, and model state conventions.

Bound work to 71,680 requests and ≤2,867,200 observations plus 7 warmups, 40 steps each. No spawned data workers. Abort on sampled RSS above 384 MiB, process time window of 60 seconds or request over one second. Check wall time and RSS every 128 requests. Enforce external 90-second process timeout. These sampled checks are watchdogs, not OS-enforced RAM quotas. The evidence budget is enforced before each read. Include source and test checks before measurements and archive failed attempts without replacement. Require predictions and count ledgers independently reproducible from the seeds. No result-based reruns, tuning or test-set access. Results compare computation within this selected task, without choosing a deployment policy.

## Results

Run [source 73f2136](../bioneuron_bench/compute_budget.py) with `python -m bioneuron_bench.compute_budget --out co1.json`, setting MKL_NUM_THREADS, OPENBLAS_NUM_THREADS and OMP_NUM_THREADS to 1 and a 90 s external timeout. The [per-decision records](compute-budget.json) cover 10,240 items per mode on Windows AMD64, Python 3.12.13 and NumPy 2.2.6. Accuracy is pooled across worlds. Time is instrumented CPU request wall time in microseconds, with quantiles across items.

| Mode | Accuracy % | Easy % | Hard % | Observations | p50 / p95 / p99 µs | Changes vs Normal |
|---|---:|---:|---:|---:|---:|---:|
| Eco | 73.63 | 90.07 | 57.17 | 10,240 | 0.5 / 0.6 / 1.0 | 2,096 |
| Normal | 79.73 | 97.11 | 62.31 | 40,960 | 0.9 / 1.5 / 2.3 | 0 |
| Boost | 83.54 | 99.71 | 67.36 | 81,920 | 1.4 / 1.6 / 2.6 | 1,165 |
| Turbo | 87.99 | 100 | 75.96 | 204,800 | 2.9 / 3.2 / 5.3 | 1,718 |
| Extreme | 92.16 | 100 | 84.30 | 409,600 | 5.4 / 6.1 / 8.7 | 1,899 |
| Adaptive | 88.63 | 99.98 | 77.27 | 96,588 | 1.4 / 4.9 / 6.5 | 1,596 |
| Yoked | 82.99 | 98.77 | 67.18 | 96,588 | 1.2 / 4.1 / 5.6 | 786 |

Adaptive improved over yoked by 5.64 percentage points [5.21, 6.10], including +1.21 on easy and +10.10 on hard items using equal-world means. The gain ranged from 5.08 to 6.54 points. Each consumed 9.43 observations on average. Adaptive made an additional 96,588 absolute-value operations and comparisons each. Their respective request-time sums were 19.72 ms and 16.81 ms. The offline yoked schedule required 0.38 ms to prepare, with 58.10 ms for both instrumented loops and schedules together. Read counts match but total work differs.

The run took 333 ms including generation and diagnostics, sampled peak RSS was 49,717,248 bytes, with 81,920 observation bytes per world. The accumulator uses scalar state and no persistent parameters. GPU and energy measurements are unavailable. Single-run timings include interpreter overhead. More observations helped on this noisy problem. Whether additional arithmetic alone helps requires holding all observations fixed, as tested in [CO2](COMPUTE_FIXED_INPUT.md).

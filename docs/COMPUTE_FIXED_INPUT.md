# CO2 • Computation with every input visible at entry

**Development protocol.** CO1 changes the number of observations consumed. Here all arms see the complete same finite input before doing any work. This is an algorithmic calibration, without neural capability claims. It shares no official score.

## Task

Five new worlds, NumPy default_rng([24107,index]) for indices 0–4. Per world draw 512 independent difficulty flags using random() < .5 for hard, then uniform [0,1) entries of a (512,8,8) tensor, normalized along its last axis into row-stochastic transition matrices P. Draw reward vectors r uniformly on [−1,1) of shape (512,8). Discount γ is .5 on easy and .92 on hard. Given P, r and γ, predict whether state 0 has strictly positive value in v = r + γPv. No feedback, label, seed, flag or future example reaches the algorithm. A zero ties to class zero. Score via independent direct float64 linear solve and check residual infinity norm below 1e−10. Abort on an ill-resolved reference margin ≤1e−10. Time the direct route including system assembly separately, avoiding any claim that iterative evaluation is optimal.

## Arms

Start v at zero. A step is one full synchronous iteration of the supplied recurrence in float64. After k steps the return tail in absolute value is bounded by γ^k/(1−γ), since transition rows preserve the sup norm bound and absolute rewards are ≤1. Use a strict absolute state 0 estimate above the bound plus 1e−10 as the sign certificate. Check all certified predictions against the independent target. Report uncertified and tie counts including those consuming all 40 steps. Retain all examples, even uncertified ones.

Eco, Normal, Boost, Turbo and Extreme use exactly 1, 4, 8, 20 or 40 iterations. Adaptive stops at first certificate or 40. Yoked control rotates realized adaptive iteration counts by one item within a world, using the previous item's length with wraparound, an offline reference requiring a pilot. Evaluate the same bound updates and comparisons on every step in every mode.

Each step includes a dense 8×8 matrix-vector multiply (64 products and 56 additions), eight scale operations and eight reward additions. Separately charge one bound multiplication, absolute value, guard addition, magnitude comparison and stop-policy test per step, one final comparison per decision, and one subtraction and division per request for bound setup. All modes perform the stop check, but only Adaptive may exit early. Report logical operations, measured latency and matched count deltas. Controller arithmetic is matched across the pair. Python dispatch and scheduling can differ. Keep controller overhead explicit in operations, without isolating it by subtracting noisy timings.

## Guards and reporting

Use the CO1 40-step limit, finally-based restoration of the Normal budget, one-shot CPU settings, watchdogs, no device changes or energy estimates, same order rotation and one artificial warmup per arm plus one for direct solve. Bound the panel at 17,920 iterative decisions, 716,800 iterations and 2,560 direct solves plus warmup. Record temporary cap, consumed iterations, prediction, hits, final certificate, tie and request time per item. Record direct timings and maximum residual. Report memory, easy/hard and aggregate accuracy, accuracy changes vs Normal, steps, correct decisions per 1,000 iterations, zero-valued ties, p50/95/99 latency, control including pilot, and descriptive 95% adaptive minus yoked accuracy intervals across five paired world indices using the public bootstrap. No tuning or rerunning based on outcome.

## Results

**Adaptive matched the 40-step arm with 63.5% fewer iterations. The direct solve was faster and supplied the reference answer.** This calibration demonstrates allocation within one iterative algorithm. It gives no evidence of a neural advantage.

[Protocol 4144082](https://github.com/mhrsdev/BioNeuron-Bench/commit/414408261b5a0d599979e190958e22dcbd092b04) preceded [source 6f8665e](../bioneuron_bench/compute_fixed_input.py). Run `python -m bioneuron_bench.compute_fixed_input --out co2.json` with MKL_NUM_THREADS, OPENBLAS_NUM_THREADS and OMP_NUM_THREADS set to 1 under a 90 s external timeout. [Paired records](compute-fixed-input.json) include 5 × 512 decisions per arm. Accuracy is pooled across worlds and time is instrumented CPU request latency in µs. “Open” counts decisions without a certificate at their last evaluated step.

| Mode | Accuracy % | Easy % | Hard % | Steps | Open | p50 / p95 / p99 µs |
|---|---:|---:|---:|---:|---:|---:|
| Eco | 81.25 | 92.12 | 70.34 | 2,560 | 2,560 | 5.1 / 5.3 / 9.3 |
| Normal | 92.42 | 98.99 | 85.84 | 10,240 | 1,434 | 15.3 / 15.9 / 28.0 |
| Boost | 96.41 | 99.92 | 92.88 | 20,480 | 1,288 | 28.6 / 35.5 / 49.8 |
| Turbo | 99.10 | 100 | 98.20 | 51,200 | 884 | 68.8 / 76.3 / 123.7 |
| Extreme | 99.92 | 100 | 99.84 | 102,400 | 173 | 135.3 / 146.9 / 253.9 |
| Adaptive | 99.92 | 100 | 99.84 | 37,363 | 173 | 39.45 / 134.7 / 139.3 |
| Yoked | 94.18 | 98.60 | 89.75 | 37,363 | 1,182 | 35.95 / 135.4 / 145.9 |
| Direct reference | 100 by definition | 100 | 100 | N/A | N/A | 9.7 / 14.3 / 20.5 |

The adaptive advantage over yoked was 5.74 percentage points [5.08, 6.41], ranging from 4.88 to 6.64 over five worlds. Equal-world gains were 1.42 points on easy and 10.09 on hard examples. Of 173 uncertified adaptive decisions at step 40, two were wrong. Yoked exhausted 40 steps without certification on 16 items. No arm had a tie or a mistaken certified decision.

Both matched arms used 191,935 controller operations plus 2,560 final comparisons each, excluding tie telemetry and interpreter overhead. They spent 131.01 and 133.08 ms on requests respectively. Including both instrumented loops and schedules cost 270.64 ms. A separate direct solve cost 26.51 ms including system assembly. Its maximum residual was 2.67 × 10⁻¹⁵ or less. Direct solve uses optimized library routines and the iteration loop dispatches from Python. This is one implementation comparison.

The complete panel took 1.07 s on Windows AMD64, Python 3.12.13, NumPy 2.2.6. Sampled process RSS peaked at 41,877,504 bytes with 299,008 input bytes per world, no GPU and no energy meter. Timing variation is descriptive. Both easy and hard groups approach saturation, limiting discrimination at high budgets.

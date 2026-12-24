# ER1 • Equal numerical budgets for two learned readouts

## Preregistered question

[Frontier](FRONTIER.md) scaled one local SNN on 32 drives without a corresponding accuracy estimate. [CO2](COMPUTE_FIXED_INPUT.md) matched iteration counts for an algorithmic solver. This separate study compares two **online learned readouts of the same recurrent state**, under identical array and update budgets. It isolates which information reaches the learner. It does not test whole-system superiority, biological fidelity, neuromorphic hardware, or energy efficiency. No score or rank.

### Shared streams

Twenty public development worlds w=0…19. Use NumPy default_rng([871031,w,source]). Source 1 draws 1,281 × 8 independent equiprobable ±1 values via 2*integers(2,size=(1281,8))−1, converted to float64. Source 2 selects the first two distinct indices i,j of permutation(8). Use input rows 1…1280. The undisclosed targets are x[t,i] x[t,j] (current) and x[t−1,i] x[t,j] (delayed). The first delayed target depends on an unobserved initial input sign. Both are balanced in expectation, without fixed label counts. These are toy readout probes with a one-step dependency.

Train prequentially on positions 1…1024. Predict each label before any feedback. Then continue with 256 unseen inputs without feedback or resets. A matched sham replaces all teaching signs by an independent sequence drawn from source 3 via 2*integers(2,size=1024)−1 (same signs for both tasks), leaving targets for scoring intact. Both receive exactly 1,024 updates. Record a no-learning baseline analytically from the zero readout's always-positive decision. No model receives task indices, RNGs, time, future labels or evaluation outcomes.

### Matched intervention

Use H=16, 64, 256, 1024. Draw one 1024 × 8 Gaussian matrix via default_rng([871032,w]).normal(size=(1024,8))/sqrt(8). Each arm stores a contiguous copy of just its first H rows. Widths are nested. Start all state and learned weights at zero. For every arm and event, follow this order.

1. Project z = W x. Add 0.75 times the previous post-reset voltage to get u.
2. Compute both firing s = 1[u ≥ 1] and clipped voltage v = min(1,max(0,u)). The new recurrent voltage equals u with firing coordinates reset to zero.
3. Choose h = s in the **spike** arm or h = v in the **clip** arm. Predict sign of q = w·h, assigning +1 at exact zero. Do not use a bias.
4. On a teaching tick only, after committing the decision, apply w ← w + h (teacher−q) (0.5/H). Every readout coordinate receives a dense update, even for zero features.

Computing both feature vectors for both arms deliberately excludes feature-specific acceleration. The clipped vector includes subthreshold positive evidence. No scale or hyperparameter selection from results. Keep widths and controls even at floor or ceiling.

### Accounting

Freeze the model array layout in both arms. W, recurrent state and learned readout comprise 10H float64 values. Scratch comprises H each for u, float firing, clipped voltage and update, plus H boolean mask bytes. Total 113H bytes, of which 80H persist as model parameters or state. Exactly H trainable values. Input 64 bytes, scheduled data, evaluator, scalar values, Python overhead and numerical library workspaces fall outside this model-array count. Require identical sizes and spike counts and matching hidden activation digests for all eight arms within a world and width. Refuse mismatches.

Charge 8H projection, H leaky integration and H readout multiply-add equivalents per decision plus H per training update. Count H threshold and 2H clipping comparisons per decision, one scalar error subtraction and one scalar scaling multiply per update, H dense readout writes per update and one reset per firing. Multiply-add equivalents are modeled arithmetic, not hardware instructions. Also report firing rate, zero drives at the readout, no-feature decisions and empirical readout norms. Single-thread loop wall time includes evaluator checks and recording but excludes setup, serialization and analysis. Arm order within each world and width is a permutation of task-major (current,delayed), teacher-major (real,sham), readout-minor (spike,clip) by default_rng([871033,w,H]). No hardware changes, GPU or energy measurement. No latency ranking.

### Analysis

Archive raw counts and decision digests by arm. The primary contrast at each task and width is the difference between **clip and spike test accuracy gains over their sham**. Include unadjusted test and train accuracies, gaps versus sham and paired differences from H=16. Retain negative effects. Use 5,000 whole-world paired resamples via default_rng(871034).integers(20,size=(5000,20)) shared across all cells and central 95% percentile intervals. Report median loop time separately. The same twenty worlds are reused. No pooling across tasks and no multiple-comparison claims. Stop on nonfinite values, prequential or resource failures. One locked execution, one numerical thread, external 180 s cap. No new inference on other benchmarks.

## Reproduce the evidence

Install this revision into an isolated environment. Set OPENBLAS_NUM_THREADS, OMP_NUM_THREADS and MKL_NUM_THREADS to 1 in the process environment. Run with a new destination.

```sh
python -I -B -m bioneuron_bench.resource_parity local-parity.json
```

The [record](extreme-demo/resource-parity.json) retains all arms and paired estimates. Every estimate triple gives the mean across 20 worlds followed by lower and upper percentile endpoints. Hit, exact zero-drive and empty-feature counts list training then evaluation. Count one reply byte per decision, +1 as byte 1 and −1 as byte 0. Hidden SHA-256 covers native float64 firing then clipped features for each event. It checks exact within-host equality between arms. Different numerical libraries, hardware or byte order may yield different hashes and timing. The first 16 units are shared across all widths within a world. Do not interpret widths as independent replications.

## Outcome

At width 1,024 the spike readout performed better on the **current** product. On the **delayed** product the two readouts had similar accuracy and the paired interval included zero at every width. These conclusions apply to the frozen readout budget and chosen synthetic inputs. They do not establish an advantage in general reasoning or energy efficiency.

| Task | H | Spike | Clip | Spike sham | Clip sham | Clip gain minus spike gain, pp [95% interval] |
|---|---:|---:|---:|---:|---:|---:|
| current | 16 | 58.34% | 57.21% | 50.29% | 50.49% | -1.33 [-4.71, 1.52] |
| current | 64 | 68.22% | 67.01% | 52.25% | 51.00% | 0.04 [-1.99, 2.15] |
| current | 256 | 76.17% | 70.66% | 52.44% | 50.53% | -3.59 [-5.20, -2.13] |
| current | 1024 | 81.35% | 72.87% | 51.93% | 50.94% | -7.48 [-9.22, -5.78] |
| delayed | 16 | 53.85% | 53.63% | 49.92% | 49.77% | -0.06 [-2.89, 2.70] |
| delayed | 64 | 54.51% | 55.82% | 50.39% | 50.12% | 1.58 [-0.55, 3.79] |
| delayed | 256 | 56.86% | 57.05% | 50.35% | 49.61% | 0.94 [-0.27, 2.19] |
| delayed | 1024 | 58.44% | 58.65% | 50.23% | 49.59% | 0.86 [-0.51, 2.30] |

Each test accuracy pools 256 predictions in each of 20 worlds. The 5,120 events per cell are dependent within worlds. Gain subtracts the corresponding independent-teacher control. Negative values of the final column favor spike. At H = 1,024 on the current task the unadjusted gap was 8.48 percentage points, while the adjusted gap favored spike by 7.48 points. Neither the small-width results nor the delayed task support a consistent preference across all eight comparisons.

| H | Model array bytes | MAC equivalents per arm | Firing fraction | Empty spike vectors on current test | Current median loop ms, spike / clip |
|---:|---:|---:|---:|---:|---:|
| 16 | 1,808 | 221,184 | 10.95% | 1,041 / 5,120 | 17.70 / 17.55 |
| 64 | 7,232 | 884,736 | 10.94% | 71 / 5,120 | 18.83 / 18.85 |
| 256 | 28,928 | 3,538,944 | 10.96% | 14 / 5,120 | 22.96 / 23.69 |
| 1,024 | 115,712 | 14,155,776 | 10.99% | 5 / 5,120 | 39.98 / 42.13 |

Current-task counts and time use real teaching. Firing fractions cover the entire 1,280-step loop. Empty spike vectors match the number of exact zero readout drives on this test. Wider layers reduced such forced positive ties while leaving overall firing fraction similar. Width also changed feature diversity, readout size and the learning scale. These data do not identify which of those mechanisms drove the improvement. A shared scalar learning rule does not equalize feature norms or optimize either representation separately.

All 640 arm runs passed numerical budget checks. This includes 819,200 decisions and 655,360 dense feedback calls. Both feature sets were always computed. The wall measurements therefore include duplicate feature preparation and hashing. They cannot measure the speed of a dedicated spike-only backend.

Protocol `190db25371ffe9bfa3a7f7bcafc7867623f4270a`, source `5cdeed0bae9294315ee9735671df3f7f2f67036f`, original receipt SHA-256 `13d8371a50a8aed9c6063ce9ec01da34138730881b8724900ae836b39bcb3927`.

[Independent replay](../audit/resource_parity.py) verified all 819,200 decisions, readout updates, paired estimates and cost formulas. The original verification matched 640 of 640 hidden activity digests. Run `python -I -B audit/resource_parity.py` under one numerical thread. The script reports native floating-point digest matches separately because underlying array arithmetic may vary by platform.

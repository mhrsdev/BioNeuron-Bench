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

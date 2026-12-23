# X1 calibration controls

Use the [same observations](EXTREME.md) across nine adapters and matched composition and adaptation on 5 worlds, 12 levels, 96 decisions per cell, partial teaching on adaptation, width 32 when applicable. Retain every result. Report raw accuracy with uncertainty across five paired worlds. No ranking, official score or substitution for full long-stream evidence. Length and scaling are separate. Each model starts cold without program semantics. Except for random guessing, an untrained readout will always choose zero and thus cannot solve zero-shot compositions. Compare learning with the feedback-only control.

Raw int16 fields are divided by coordinate ranges (2,255,3,32,3,3,16,16 then 3). A trace retains features at prediction time for up to five steps of delay. On mistakes the default rule adds 0.1 × features to the target and subtracts the same from the prediction. Ties choose the lowest class.

| Fixture | Computation |
|---|---|
| random | Independent uniform integer |
| linear | Multiclass perceptron |
| lif | Fixed Gaussian projection, discrete leaky integrator (retention 0.75, threshold 1, hard reset), trained linear readout |
| adaptive_lif | Same plus threshold increment .4, retention .9 |
| mlp | One tanh hidden layer. Mistake-driven backward hidden update at .01 with saved activations and feedback-time weights |
| recurrent | Fixed tanh ring with gain .7, learned readout |
| associative | Nearest per-class centroid. Unseen classes ignored after first teaching |
| local_snn | LIF features. Spike fan-out to four integrate-and-fire outputs. Earliest crossing for constant drive at threshold 1 per tick. Silence chooses zero. Local signed feedback adjustment .25 on active contacts |
| biophysical | Passive conductance control only. 1 ms exact constant-conductance step, 50 pF, leak 5 nS at −65 mV. Positive and negative projections drive 8 nS per unit toward 0 and −80 mV. Linear readout on voltage displacement divided by 20 mV. No species fit, biological evidence or eligibility |

## Scaling preregistration

Exercise local_snn with widths 32,128,512,2048,8192,32768. One reset per width, model seed 873. Use 32 synthetic drives sampled as int16 from NumPy default_rng(1347), integers −1 through 3, shape 32 × 40. No accuracy score. Exercise one immediate teaching update per drive with target tick mod four. Cross-check every spike, weight touch and prediction against a separate dense decoder. Measure prediction-plus-update wall time per width with a single BLAS thread, declared array state, and actual activity. A single trajectory for accounting cannot establish throughput ordering.

Dense MAC counts cover projection, recurrence and readout (centroid distance reductions for associative). Synaptic events count sparse spike fan-out at the local_snn readout only. Other paths use dense arrays. Weight updates count writes in adjustment kernels. Array payload excludes Python, allocator, RNG and scratch space. No direct energy meter, whole-program operation count, matched deployment or ranking.

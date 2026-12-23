# R4 | Independent labels with matched class-conditional observations

Development-only candidate on the binary online exercise. [R3](FEEDBACK.md) preserved observations while replacing labels to isolate the feedback route. Here both arms retain the intended relation between class and observation. No change to archived scores or releases.

## Data and controls

Generate 32 fresh worlds, each with levels 1–7. Use independent PCG64 streams from NumPy default_rng with SeedSequence([782407, world, level, source]), worlds 0–31. Source 0 controls polarity and observation noise. Source 1 makes independently shuffled blocks of 24 zeros and 24 ones. Source 2 draws 96 independent fair bits without rejection. Source 3 supplies an unused model initialization seed independently of data sources. The controls are deterministic. Reinitialize separately for each arm and level.

Each arm has 48 support and 48 query trials, width 16. Every trial is scored **before** feedback. Reuse exactly the same task polarity, nuisance draws, gain, position and phase per trial. For either label recover the latent class by XOR with task polarity, add signed amplitude .65 in support and .57 in query to coordinates 0–2, with the released online task's uniform noise and level-specific modifications. Level 5 uses an eight-step gain switch. Level 6 adds nuisance shift and query attenuation. Level 7 uses held-out inversion × gain. Clip after these changes. Evaluate both counterfactual observations from the same noise field. Never show either the unselected observation or the random seeds used to construct the world to a predictor. Neither model receives trial metadata. This is trusted local development code without adversarial containment.

- Feedback only. Use [R3](../bioneuron_bench/blind.py) unchanged. Predict the minority of previously seen labels, tie to zero.
- Input-aware. Use a 16-weight online perceptron, no bias, no prior task knowledge, no scaling, all weights initially zero. Predict 1 iff the dot product is positive. On a mistake add (2y−1)x to the weights after scoring. No update on a correct trial. No fit between streams or hyperparameter search.

## Analysis fixed before measurement

Report each raw confusion matrix, percentage positive, prediction receipt and input receipt. Require both classes in each complete scored cell for BA, otherwise report BA unavailable without exclusion from raw results. Summarize each level and across levels with equal weight. Primary endpoint is raw accuracy on independent labels for each model. Also report original balanced-schedule minus independent accuracy and paired input-aware minus feedback-only accuracy. Average levels within each world, resample whole worlds together (10,000 draws, NumPy seed 271828), show central 95% intervals in percentage points and all world means. Do not resample individual decisions.

The candidate passes this development check only if all of the following hold on the pooled analysis. The feedback-only independent accuracy interval lies entirely inside 47–53%. The interval for its balanced minus independent accuracy lies above zero. The independent input-aware accuracy lower bound exceeds 80%. Its paired advantage over feedback alone has lower bound above 20 percentage points. These are pragmatic checks for this one simple exercise, not universal performance thresholds. Report failure without further sampling or tuning. Keep per-level failures visible.

Balanced accuracy uses realized class denominators and can be biased even under a fair stream when an adapter responds to past counts. Report it separately. Exact 50% independent raw accuracy in expectation for the blind adapter follows from conditional independence of the next label from prior feedback. This claim does not require the finite sample mean to equal 50%. No test here validates general intelligence, all possible feedback strategies or other axes.

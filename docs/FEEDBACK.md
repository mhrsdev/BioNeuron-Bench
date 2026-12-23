# R3 | Can feedback alone beat the uniform reference?

Post-release development check. No changes to the released task stream, score or participant rules. A pilot on the eight named axes below motivated this check, so the balanced results are **exploratory**. The independent fair-bit control and analysis were specified before running that control.

## Protocol

A blind adapter ignores every input. Each cell starts with d = 0. Predict 1 if d is negative and 0 otherwise. Only on a scheduled feedback call after the prediction and its possible scoring, update d by +1 for label 1 or −1 for label 0. No phase flags, block lengths, labels for held-out events or future observations reach the estimator. This is a negative control for input dependence and a genuine online learner of past label counts.

Use unchanged public generation and trusted runner on online, continual, reversal, adaptability, efficiency, scalability, short_memory and sequence_prediction. Use width 16 throughout, seven levels and five paired world indices. The final two exercises are controls with no feedback on scored observations. Retain all original score and feedback flags, including unscored teaching. For a paired counterfactual replay, change each event's label to an independent fair bit drawn from PCG64 via NumPy default_rng with SeedSequence([4709, axis index in AXES, level, world index]). Leave inputs and event flags untouched. Counterfactual labels intentionally remove the predictive relation to inputs. This comparison only tests the blind adapter.

Raw accuracy is primary because independent labels need not give exactly equal class counts. Balanced accuracy is descriptive. With finite data, balanced accuracy reweights events using realized class frequencies and can shift even under independent labels. If either class is absent in the scored set the paired exercise fails. Report all 280 pairs, counts, and mean raw difference in percentage points across levels within each paired world index. Give central percentile intervals over 10,000 whole-world bootstrap samples with seed 271828. Five independent groups give limited precision. Neither measurements nor intervals confer eligibility.

## Why uniform guessing and an input-blind learner differ

A uniformly shuffled block contains n occurrences of each label. Given j ones in the first k observations, the conditional probability of a correct minority prediction is (n−min(j,k−j))/(2n−k). Weight each j by C(n,j)C(n,k−j)/C(2n,k) and average over k from 0 to 2n−1. A fully observed balanced block returns d to zero at its end without a phase signal.

For n = 24 the expected accuracy is 58.0506%. For n = 8 it is 62.7880%. The continual schedule alternates fully observed 16-element blocks with equally long balanced blocks without feedback. Therefore its expected overall accuracy is 56.3940%. In reversal and adaptability, teaching also leaves d at zero before a scored 48-element feedback block. Online, efficiency and scalability have two consecutive scored 48-element feedback blocks. Short memory and sequence prediction have no scored feedback, so a constant response on those scored blocks gives exactly 50%. Independent fair labels give conditional expected raw accuracy 50% in every case.

The issue is finite-population depletion. Balanced permutations make the conditional distribution depend on previously revealed labels. A prequential score above 50% alone cannot establish use of content. For future online protocols, generate classes independently or disclose the sampling process and include a strong feedback-only baseline. Preserve balanced holdout sets for label-withheld evaluation when appropriate.

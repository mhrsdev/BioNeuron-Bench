# BNS13-D1 | Proposed 100,000 point allocation

This is an **unratified research candidate**. No score can be promoted from this interface. All prior contracts, including [X1a](EXTREME_BNS_UPDATE.md), remain unchanged. This version is a design lock for independent review and synthetic conformance fixtures only. No existing entrant or development observations enter calibration. The proposed weights and thresholds are engineering choices, with no claim of empirical fairness or psychometric calibration.

## Contract and paths

| Category | Points | Fixed endpoint IDs | Domain |
|---|---:|---|---|
| online |10000| cold, online, few_shot, unlabeled | cognitive |
| continual |10000| immediate, final | cognitive |
| knowledge |12000| acquisition, direct, delayed, interference, correction, persistence | knowledge |
| reasoning |10000| rules, composition, causal | cognitive |
| transfer |8000| generalization, transfer | cognitive |
| multimodal |8000| temporal, spatial, joint, waveform | cognitive |
| adaptability |7000| reversal, drift, budget | cognitive |
| biological |10000| voltage, events, spines | biological |
| robustness |5000| noise, fault | cognitive |
| speed |5000| ready, update, sustained | efficiency |
| resources |5000| inference, learning | efficiency |
| scalability |5000| width, horizon | scalability |
| grand |5000| integrated | cognitive |

A complete panel covers all 13 categories, every named endpoint, all 12 [levels](EXTREME.md) and five replicate groups 0–4. Each endpoint row must be present exactly once. Within each category use equal weight for every endpoint, level and replicate. These conventions preserve the allocation independently of how many probes an endpoint needs. Report each endpoint, level and replicate including incomplete evidence. No imputation or best-run selection.

Each run belongs to one declared class (single_neuron, network, biophysical or general). Publish class-specific breakdowns only for independently reviewed instances of that class. Other classes stay null. Full panels use the same formula. A partial class report preserves complete endpoint observations but cannot generate a full candidate. Class, pretraining, feedback, resets, external memory, external classification, gradient, hardware, precision and budget policies define comparison strata. Do not compare across strata without a matched protocol. No cross-class leaderboard is implied.

## Fixed reference inventory

The code generates one public reference manifest from the formula version and exact Cartesian grid. Each cell specifies:

- Four classes and 1,000 scored decisions, except for the following explicit replacements. Independent fair labels before causal presentation, no finite class quotas on feedback streams. Score before any scheduled feedback. Complete-system comparisons also require an independently frozen nuisance, drift, noise, teacher, transformation, budget and recovery schedule. No selection of k, tasks, exposures, tracks, seeds, class, devices or precision by a participant after seeing the challenge.
- Continual has eight classes, eight scored probes per task and 10, 100, 1,000 or 10,000 tasks in successive three-level groups. Immediate and final use the same items. Retain per-item losses, gains and task forgetting separately. Knowledge uses four classes and N scored probes at N independent facts. N is 100 at levels 1–2, 1,000 at 3–4, 10,000 at 5–6, 100,000 at 7–9 and 1,000,000 at 10–12. Persistence requires fresh-process recovery. Neither repeated exposures nor external lookup are internal capacity.
- Joint uses two classes. Waveform uses eight classes, 1,000 probes each at 50, 100, 200, 300, 500 ms and one second from the same balanced, locked evaluation population (no test feedback). Store six separate hit counts. The aggregate gives every prefix equal weight. Biological endpoints use experimental evidence instead of classes. Scaling requires actual width or event counts at base 32 or 100 respectively, enlarged by 2^(1+floor((level−1)/2)).

- Biological voltage and spine response require 10,000 aligned mV samples per independently specified specimen condition. Use score max(0,1−RMSE_mV/a), with a = 20 mV for voltage and 1 mV for the paired spine nonlinear residual (joint response minus sum of isolated responses, including both matched timing conditions). Require real reference traces, matched sampling, voltage baseline and measured spine locations. For events, pool chronologically matched upward crossings within ±2 ms, each used once, over that observation profile. Require at least one reference event and compute 2TP/(2TP+FP+FN). No simulated template or all-silent trial can certify biological fidelity.
- Grand must consist of 1,000 causally scored four-way decisions in a single world trajectory per replicate across all 12 levels (1,000 per level), with held-out composition, learning, memory, transfer, drift, faults and hard adaptive resource limits acting jointly. No unauthorized resets. Do not combine isolated skill tests to populate this endpoint. Require complete state-transition and cost receipts, including failures. Budget adaptation is measured on accuracy under externally fixed equal limits, with per-mode accuracy and cost separately required. These policies still need physical task validation and an independent judge.

## From raw evidence to points

For each classified endpoint compute p = correct / required observations and q = (k p−1)/(k−1), retaining below-chance values. For a uniform guesser the conditional expected q is zero on the prescribed fair independent streams. This does not classify individual models as random. Retain raw rates, report signed uncertainty and flag chance-compatible category intervals. Use calibrated control experiments before interpreting any flag.

For speed, resources and scaling, use q−max(q,0)×(1−d) so additional cost cannot improve negative quality. All cost terms require measured positive quantities on a common fixed online workload. Failure or unavailable metering prevents full scoring. Under the matched profile define:

- Speed d = 1/(1+ms) for synchronized median ready prediction or update in milliseconds, and rate/(rate+1000) for sustained complete examples/s.
- Resources d = geometric mean of 1/(1+c/a) for model-resident bytes (1 MiB), active arithmetic operations (100,000) and attributable metered energy (1 mJ), separately for inference and learning. Count multiply plus addition as two. No power-limit proxies.
- Scaling d = sqrt(min(1,rate/base_rate) × min(1,base_bytes/bytes)). Require audited state bytes, physical workload counts and comparable synchronized clocking.

Take an arithmetic mean of signed values **before** clipping to [0,1] once per category. Multiply by its allocation. Let A be the sum of allocated points and C = 200000 × the least normalized category. Proposed candidate = min(A,C). Display A, C, final candidate and all bottlenecks, even if the bound exceeds 100,000. A genuine zero category removes the entire candidate's numeric value by giving zero. Missing evidence instead yields null. This stringent noncompensation choice can compress rankings and hide improvements. It is a hypothesis for audit. The per-category and uncapped points remain essential.

Five normalized domain profiles divide the sum of points in each domain by the sum of allocations in that domain. Report on [0,1] and [0,1000], without adding them again. Illustrate a possible alternative cap using the weakest grouped domain instead of category, and the earlier five-input envelope (100000 × min(geometric mean of five, 2 × minimum)). The latter is a formula sensitivity comparison on identical synthetic domain profiles only. It is not a recomputation of historical scores.

Bootstrap five whole replicate indices jointly across every endpoint 10,000 times with NumPy seed 271828. Recompute the clipping, cap and candidate for every resample. Central 95% intervals are descriptive. Preserve signed category and domain information. They cannot establish generalization from five correlated cohorts without additional validation.

## Eligibility and calibration boundaries

Before any potential real use, a separate judge must register the manifest digest, participant class, all exposures, split and seed commitments, version and budgets. It must preserve raw receipts plus verified canonical SHA-256 digests of each row including its cell identity and metadata. The evaluator receives a separate precommit and independent receipt file, never trusting a participant-supplied approval bit. These arithmetic checks verify internal consistency, not signatures, execution isolation or the scientific sufficiency of the data. An adversary supplying both sides can fabricate a fixture. This interface always returns an unavailable official score.

Preregistered synthetic sensitivity checks include five equal profiles at 0, .25, .50, .75 and 1, all categories perfect except robustness at .1 and at zero, all perfect except knowledge at zero and a symmetric ±.1 signed null. Confirm endpoints, chance and clipping, monotonic resource accounting, cap compression and null eligibility on partial evidence. No entrant output may select the formula. No change to published releases.

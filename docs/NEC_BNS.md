# BNS13-D2 · Continuous challenge integration

**Unapproved parallel draft.** No official result, ranking, calibrated weight, stable release or evidence of physiological mechanisms. This registration does not modify the released RC, [BNS13-D1](BNS13_PROTOCOL.md) or [NEC-D1](NEC.md). All model evidence here uses public synthetic worlds. No private or sealed evaluation.

## Gaps at registration

The RC combines arithmetic checks and development panels but lacks a complete adjudicated subject across all categories. The separate NEC-D1 experiment supplies continuous behavior and paired interventions. Its own 100,000-point diagnostic reuses anchors, clips excess at the world level and counts several costs already represented in BNS13. Adding that number directly would double count and change the range. The A0 track lacks the same intervention contract. [NS1](NEC_SHORTCUT.md) through [NS4](NEC_CERTIFICATES.md) show why uncertainty or successful rejection alone cannot establish valid answers. These studies are not input rows.

## Prospective integration

All original 13 allocation ceilings, endpoint requirements, five domains and class rules remain. Only the 5,000 Grand points have a parallel definition. Keep the 12-level integrated trajectory and require a second five-stage trajectory for the same model, profile and hardware. Give these two endpoints equal weight within Grand. This symmetry is a proposal to test. It was not selected from observed scores. The live NEC stream already evaluates retention, recovery and learning. Their separate breakdowns are diagnostics and add no further points.

Use all 20 NEC worlds 160–179 in increasing order. World offset modulo five defines the preassigned D1 replicate group, four worlds per group. Each observation enters equally within its label and stage. For each world and stage let b be the mean of the two solvable class recalls, with abstention counted as wrong. Define q = 2b−1, c = coverage over solvable tests, u = fraction of unresolved cases rejected and e = Brier error across all tests. Follow D1's confidence semantics: probability of a correct substantive answer, zero when rejected. Both solvable labels, anchors and unresolved trials must be present.

Define d = 0.5 + 0.25 c u + 0.25 (1−e) and n = q−max(q,0)(1−d). Negative excess remains unchanged. This puts at least half of positive performance on correctness, with equal remaining allowances for coverage with valid rejection and confidence quality. Always answering obtains no rejection allowance. Constant binary decisions have zero signed excess, rejection of everything yields −1, and errors cannot gain points by degrading calibration. For nonconstant chance behavior, one-sided discount can produce a negative mean. Show raw and signed values.

Take unweighted means of n over five stages and four worlds per group, then combine groupwise with the existing signed integrated trajectory mean at NEC share 0.5. Average the five mixed signed replicates before clipping to [0,1] once at category level. Recompute the five domains, uncapped sum, weakest-category cap, limiting categories and candidate using the [D1 procedure](BNS13_PROTOCOL.md), retaining raw signed levels. Resample the five joint groups with replacement 10,000 times using default_rng(271828). This grouping is fixed for reproducibility, not evidence of natural dependence. Report separate NEC world intervals with the existing 20-world percentile routine.

Sensitivity only: show NEC shares 0, .25, .50, .75 and 1 on synthetic profiles with all categories at .7 except Grand's original endpoint at .6 and NEC set to −1, 0, .6 and 1. Include a weak .05 robustness category contrast with NEC at 1. The extremes are hypothetical formulas, never exemptions to evidence gates. No selection among weights. Full synthetic arithmetic tests are isolated from measured runs.

## Frozen experimental design

Use the public [NEC-D1 generator and adapter contract](NEC_GUIDE.md) unchanged. From a fresh adapter per arm and world, run all five stages in one lifetime, including the stage 4 eight-address fault and stage 5 queries about the 32 stage 1 anchors. The staged load increases and the logical budgets shrink. This schedule does not guarantee monotonically decreasing accuracy. Verify schedule identity, stage counts, anchors, rest, feedback and budgets. No checkpoint restoration or extra teacher exposure.

| Arm | Rest | Modulation | Role |
|---|---|---|---|
| A | off | off | sole NEC endpoint |
| B | on | off | paired rest |
| C | off | on | paired gain |
| D | on | on | interaction |
| S | sham | off | computed rest update discarded, charged 64 units × 64 ticks |
| Z | off | off | always zero, no learning |
| R | off | off | always abstain, no learning |

A and S must match exactly on live decisions, confidence, live operation counts and reported changes. B, D and S pay equal rest work. S performs arithmetic on a temporary vector without an in-place update, so memory traffic and elapsed time need not match. A and S may each answer correctly. The placebo receives zero **incremental** credit. Controls Z and R must produce n = 0 and −1 respectively in every stage. Include paired world contrasts B−A, B−S, S−A, C−A and D−C−B+A without any reward for resting or modulation. Show per-stage counts, correct and rejected by class, calibration, uncertainty, first and last anchor accuracies, acquisition, rule, stage-4 to stage-5 anchor change, charged operations, wall costs, sampled process RSS and logical state. GPU and energy are unmetered. These costs cannot populate physical BNS metering.

Only the built-in public adapter is measured in this run. Trusted local adapter factories can implement the same interface, including a separate sham factory. No external imports by submitted name. D1 identity checks and complete traces cannot exclude hidden Python state, secret resets or malicious participants. Any such concern blocks adjudication. Use one numerical CPU thread, inherited D1 per-world guards, 512 MiB sampled RSS and external 240 s timeout. Save full compressed evidence outside the repository and compact public reports. Hold source and off-panel tests for independent review before the single development run.

## Failing closed

* The raw-to-points adapter consumes a complete validated D1 input triplet, never its reported total, and a complete independently checked NEC receipt with all seven arms, 20 worlds and 5 stages. The D2 plan must bind the D1 precommit, fixed configuration, adapter identity and schedule digests. A separate review must bind both inputs, the full trace digest, participant metadata and precommit. Duplicate, malformed and mismatched evidence is rejected. Missing, unsupported, failed or unreviewed evidence produces null aggregate fields. Never reconstruct missing C, D or S from another arm or substitute A0.
* Reviewed arithmetic is still unauthenticated. Synthetic test fixtures can exercise every numerical path but never validate a participant. The built-in public demonstration has no complete D1 base, authenticated judge, matched energy or signed commitments. Its combined candidate, classes, domains and official score remain unavailable. The report may show NEC alone and a **separate** mathematical sensitivity table.
* A release would require independent acceptance of this weighting and the coverage policy, isolated execution, authenticated precommit and audit, non-public held-out worlds fixed before exposure, full 20-replicate checks across the base inventory as well as NEC, externally measured costs and an independent judge. D1's five-group fixture cannot meet those requirements. No local option can confer official eligibility.

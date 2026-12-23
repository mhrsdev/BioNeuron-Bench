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


## Observed public demonstration

[Registration 64bb392](https://github.com/mhrsdev/BioNeuron-Bench/blob/64bb392344a294faef0529873d7a2b0ed1520357/docs/NEC_BNS.md) preceded [panel source c520ae4](https://github.com/mhrsdev/BioNeuron-Bench/blob/c520ae419e13dcc49ed9e51e48dcb6ba34c1ecd3/bioneuron_bench/nec_bns_panel.py). See the [report](nec-bns-example/report.md), [static HTML source](nec-bns-example/index.html), [raw stage receipts](nec-bns-example/panel.json), [machine-readable summary](nec-bns-example/summary.json) and [stage means](nec-bns-example/stages.csv). **No combined score is available.** The public development adapter is a scripted solver with known operation semantics and indexed memory. The synthetic arithmetic table is separate.

The run processed 257,380 recorded ticks in 140 uninterrupted trajectories, with 700 stage receipts. Panel generation took 9.15 seconds including trace recording through collection, excluding final validation and export. For the primary A arm, signed NEC was 0.81612 [0.81374, 0.81842]. Its balanced accuracy dropped from 0.96597 in interference to 0.83757 under extreme stress and reached 0.84930 at endurance. All unresolved tests were rejected. The known constraint grammar and address cues limit interpretation of this finding.

Actual rest minus sham was +0.03218 [0.03113, 0.03318] on signed NEC. Sham and A had identical live response digests in every world. Stage 4 recall before rest was 480/640 for both B and S. After rest it was 640/640 for B and 480/640 for S. Since the adapter retains a supervised secondary trace undamaged by the fault, the rest operation can repopulate erased entries. The stage 5 minus stage 4 endpoint is flat because recovery occurs **within** stage 4. Modulation alone changed signed NEC by +0.00013 [0.00012, 0.00015]. These effects do not establish a biological mechanism.

Across 20 worlds A charged 202,136 logical operations. S charged 284,056 and B charged 284,506. Rest itself cost 81,920 in both S and B. Later live operations differ because restored addresses can change early exits. Z and R scored 0 and −1 as specified. The reported 4,096 state bytes count two dense buffers. The adapter also holds scalar state and runtime objects. Do not interpret that buffer limit as total process memory.

At share .5 in the synthetic table, signed NEC −1 and integrated .6 give Grand −.2 before clipping. The candidate is zero even though the sum is 66,500. With NEC 1 and a weak .05 robustness category the sum is 67,250 but the cap is 10,000. The original cap can dominate any proposed weighting. This table is sensitivity evidence only.
## Running this draft

Use a source checkout, one CPU thread, the project's Python requirements and a fresh directory. Limit OpenBLAS, MKL and OpenMP to one numerical thread and apply a 240-second external timeout to the panel. The unit tests use only the off-panel schedule 9999 and a replicated structural fixture, never an eligible model.

```sh
python -B -m unittest discover -s tests -p test_nec_bns.py
python -B -m bioneuron_bench.nec_bns --out d2-local
```

The local run creates a compressed per-tick judge trace and a compact panel. Keep traces away from adapters because they include retrospective targets and outcomes. Recompute the compressed file digest before checking claims about a particular recording. Independent reruns vary in timing and memory, so compare canonical schedules and behavioral counts separately. The demonstration source digest covers the adapter file, not its interpreter or a complete execution environment.

| Output | Interpretation |
|---|---|
| trace.jsonl.gz | Raw judge rows in world and arm order, including scheduled feedback, faults, rest and logical operations |
| panel.json | All schedules, raw stage evidence, live-response digests, compressed trace digest and machine information |
| summary.json | Normalized stage means, calibration, contrasts, blockers, and a separate arithmetic sensitivity fixture |
| stages.csv | One row per arm and stage, fields averaged across worlds, signed lower and upper limits |
| report.md and index.html | Static reading views. No executable model outputs or network calls |

Stage raw labels zero and one are counts over solvable tests, and unknown is the unresolved count. Correct and reject fields are counts by true class. First and last are hits out of 32. Acquired and rule are hits out of 4, 6, 8, 10 or 12 by stage respectively. Managed milliseconds sum the timed event paths and exclude harness work. Rest counts and time are subsets. No credit is awarded for lowering self-reported costs.

### Adapter boundary and independent custody

For a trusted local experiment, supply fresh zero-argument factories for a model and its sham variant to [run_panel](../bioneuron_bench/nec_bns_panel.py). The required adapter has `modulation`, `lifetime`, numeric `weights` and `trace` buffers with persistent identity, `buffers()`, `observe(op, args, budget)`, `update(op, args, label, dose)` and `internal(kind, args)`. See the [built-in adapter](../bioneuron_bench/nec_adapter.py) for the exact returns. Sham must discard rest updates while paying the same logical work. Other interfaces are unsupported for this strict track. An in-process factory is trusted code and cannot be used as a sandbox.

```python
from bioneuron_bench.bns13 import loads
from bioneuron_bench.nec_bns import calculate
from bioneuron_bench.nec_bns_report import export
from pathlib import Path

panel = loads(Path("d2-local/panel.json").read_bytes())
report = calculate(panel)
assert report["candidate"] is None and report["bns"] is None
export(report, "d2-replay")
```

A separate arithmetic test can call `calculate(panel, (submission, precommit, review), plan, proof)`. D1 inputs must satisfy the original BNS13 schemas. The functions `link` and `receipt` define expected D2 fields. They check consistency only. A judge would have to independently retain the prospective plan, identify the executable and settings, verify matching hardware across receipts, reconstruct the event log and authenticate the review. Self-issued inputs can imitate those fields. The implementation neither authenticates a signer nor runs untrusted code. It cannot authorize a score.

### Post-run identity check

An independent review found that the synthetic example could bind two inconsistent machine descriptions without requiring equality. The post-run contract now requires non-development receipts to include an identity block with the complete D1 model, machine and profile. CPU, operating system and GPU must match the NEC measurement header. Class, configuration, hardware and policy must also match the base evidence canonically. Recomputing both commitment and receipt on divergent descriptions fails. Nine tests passed, and replaying the saved development panel reproduced all four report files byte for byte. No measurement was repeated and the formulas did not change. Equality of metadata does not verify that the statements are true.

### Independent trace replay

Run `python -B -m audit.nec_bns OUTPUT` on a complete local output folder containing the compressed event log. The [audit](../audit/nec_bns.py) reuses the public generator, rebuilds stage counters and signed contrasts, checks that aggregate awards stay unavailable, and verifies the erased anchor paths on the built-in demonstration only. In the recorded demonstration the intact signed trace restores each of 160 erased keys per active-rest arm to magnitude 0.25. That clears the 0.2 decision threshold, yielding confidence 0.625 without inferring a lost label. The compact published report excludes the full trace.

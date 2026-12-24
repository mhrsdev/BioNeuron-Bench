# Independent reproduction packet for the development branch

Use this checklist when a second operator needs to check a specific public development result. [REPRODUCIBILITY](../REPRODUCIBILITY.md) covers earlier public examples. This document covers the subsequent installed participant workflow, its evidence limits and handoff. No packet certifies a submission. Official intake, ranking and stable release remain blocked under the [acceptance ledger](EXTREME_GATES.md).

## 1. Identify what is being checked

Choose a mode before reviewing results. Preserve each conclusion separately.

| Mode | Minimum material | What can pass |
|---|---|---|
| Source and inventory | Full immutable revision, exact wheel digest, package lock and checkout | Consistency between reviewed source, installed package and named public evidence |
| Local replay | Above plus original pinned inputs, source bytes, receipt directories and plan | The existing verifier reconstructs the evidence it actually covers |
| Independent calculation | Above plus a separate implementation and its own log | Recorded decisions and statistics agree within the specified audit scope |
| Fresh reproduction | Trusted implementation inspected independently, same data and schedule, isolated new environment | A new run matches specified predictions and counts under the declared conditions |

A fresh run cannot be inferred from a successful replay. A calculation that reuses the generator does not establish independent task design. A participant may have access to the public schedule. Neither the CI system nor a local virtual environment is an isolation boundary for untrusted code.

## 2. Freeze a packet before transfer

- [ ] Record the full revision and wheel SHA-256, build command, Python, installer, optional dependencies, OS, hardware, precision, BLAS and thread counts. Several revisions may share the same package version. Record the exact platform of any timing claim.
- [ ] Name the question, model and version, information regime, training history, external memory, declared costs, workload and exclusions. Include code and weight digests separately. Describe any hardwired rules, encoders, storage and data access. A wrapper hash cannot establish which weights it used.
- [ ] Retain the original precommit, input and output digests, ordered commands, seeds, all attempted directories, logs, run order, time limits and failure reasons. Keep prior failed attempts separate. Do not edit measurements to fit a verifier's newer schema.
- [ ] State which files may be shared. The public repository should contain only approved evidence. Local traces, recordings, raw identifiers, control secrets and unreviewed code do not belong in the published packet. Arrange independent authorized access by reference or mark the corresponding check unavailable.
- [ ] Compare the digest of each received artifact against an independently obtained pin. Retain the packet read-only, separate from fresh outputs. If evidence was redacted, issue and identify a separate derivative. Never substitute it for the original signed record.

## 3. Check installed source and scope

Use a fresh environment with the [development checkout](../README.md) and its reviewed wheel. The [candidate instructions](../INSTALLATION.md) select the older RC, which lacks these participant commands. For earlier development records use the [matching offline evaluator](PARTICIPANT_RECOVERY.md). Test from outside any source directory with `python -I -B -m pip check` and `python -I -B -m bioneuron_bench.release_scope show`. When the environment omits pip, use `uv pip check --offline --python PATH_TO_INTERPRETER` for dependency consistency. From the matching reviewed checkout, run these checks with the same interpreter, with assertions enabled.

```sh
python -I -B audit/build_identity.py --checkout .
python -I -B -m bioneuron_bench.release_scope verify docs/release-scope --checkout .
python -I -B audit/scope.py
```

[SC1](RELEASE_SCOPE.md) covers 37 endpoints × 12 levels × 5 replicates. It currently reports **0 of 2,220 adjudicated slots**. The source digest covers the files listed in that protocol. Retain a separate digest of the full archive. Stop on a mismatched digest, changed scope, missing declared file or failed verifier. Preserve the attempted packet and failure log. If the required original environment, inputs or independent pins are unavailable, mark the affected check unavailable. Do not regenerate a lock or drop a track to manufacture a passing comparison.

## 4. Pick the correct verification route

| Packet | Replay and independent boundary |
|---|---|
| [X1a custom reports](X1A_CUSTOM_CHECK.md) | Verify the original inventory and feedback policy. Without a [complete capture](X1A_COMPLETE.md), predictions made on writes are unavailable. For a new complete capture verify the independently retained pin. Neither route authenticates learning. |
| [CX7 index](PARTICIPANT_SUMMARY.md) | Preserve the exact bundle, plan and four exports. Use `participant summary verify` with the same inputs. The verifier reads models as bytes. Never import a received model. A pin created from supplied results records a claim after the fact. |
| [CX2](NEC_CUSTOM.md) and [CX3](NEC_REPEAT.md) | Require the original trace, source, configuration, platform, declarations and manifest. Separate a new process reproduction from a second replay of the same trace. Describe trace retention and exact replay in [MD1](NEC_DISCLOSURES.md) terms. |
| [CX4](PARTICIPANT.md) and [CX5](PARTICIPANT_STREAMS.md) | Inspect stream and decision digests, feedback timing, lookup capacity, counts, failed arms, and all per-world reports. Keep temporal, driven and autonomous results separate. Report critical positions and filler transitions separately. |
| [CX6](PARTICIPANT_PAIRS.md) | Require the original split and declarations or the exact approved AV2 digests. The verifier checks aggregates and exports. It cannot recover the actual per-pair predictions. A cross of 24 by 24 items has 48 source items. |
| [CX8](PARTICIPANT_CONTINUAL.md) | Keep lifetime order, complete decision tapes and peak-byte declarations. Distinguish absent, unsupported, partially tested and abstaining. Retain successes per scheduled decision and correct per answer. Zero answers imply undefined conditional accuracy. |
| [ER1](RESOURCE_PARITY.md) | Standalone readout-control evidence. Use `python -I -B audit/resource_parity.py` for the archived public panel under the pinned numerical environment. Do not pool it with participant scores. |

[ER2](RESOURCE_SWITCH.md) is a separate task-switch readout experiment with a trusted participant callback. Require the first-phase pairing, observed activations, update schedule, agreement versus disagreement counts and declared cost limits. Treat callback operating costs as declared even when a reviewed starter passes.

For a CX7 replay without paired inputs, substitute actual local paths for the three placeholders. Use a separate writable scratch location for verification. Add the [required paired input arguments](PARTICIPANT_SUMMARY.md) to the first command if CX6 is present.

```sh
python -I -B -m bioneuron_bench.participant summary verify BUNDLE PLAN OUTPUT
python -I -B audit/participant_summary.py BUNDLE PLAN OUTPUT
```

Confirm that the independent calculator in the selected revision accepts every included track. The extended CX7 calculator accepts optional CX8 rows alongside the original CX2, CX4, CX5 and CX6 inventory. It was checked on separate retained packets of 184 CX8 index rows, 93 demonstration rows and four declared rows. No single mixed participant was evaluated across all tracks. For the Admitted-128 CX8 starter, the dedicated `python -I -B audit/participant_continual.py SMOKE_ROOT` checks the expected `bundle`, `plan.json` and `out` arrangement. A starter-specific check cannot validate another learner. If a mixed bundle is unsupported by the selected audit, label the independent mixed check unavailable. Do not remove a track from a pinned bundle to produce a passing result.

## 5. Record independent findings

- [ ] Record each command, exit status, checked and skipped tests, exact digests, comparison tolerance and the first divergence. Separate all unavailable evidence from measured zero. Include full denominators for worlds, tasks, decisions, labels, abstentions and participants.
- [ ] Recalculate counts before derived metrics. Resample independent worlds or source groups. Preserve the pairing across arms, the signs of effects and uncertainty intervals. Do not count repeated queries, control arms or sample prefixes as additional independent subjects.
- [ ] Compare dynamic timing, memory and telemetry separately from decisions. Numerical bytes can vary with platform and libraries. Separate compact payload, allocated arrays, operating-system resident memory and scratch. Keep inferred operations separate from measured hardware counters. Separate evaluator scratch from any transient allocations inside an untrusted or unmetered callback. Record unavailable energy as N/A.
- [ ] Report each mode as passed, failed or unavailable with an evidence location. A disagreement requires investigation. Neither a new run nor a regenerated report supersedes an earlier failure without explanation.

## 6. Keep remaining decisions open

A local packet cannot close the following [release requirements](../MASTER-ROADMAP.md).

1. Independent ratification of scoring, coverage, resource budgets, eligibility, appeal and failure rules. [D2](NEC_BNS.md) is supplementary.
2. An independently operated [judge](../JUDGE.md), protected precommit, controlled execution, separate trusted review, fresh draws, prior-exposure checks and approved handling of untrusted participants. [RG1](NEC_RELEASE_GATE.md) tests evidence structure and still blocks release.
3. Complete evidence across required panels and held distributions. Known-family solvers, lookup controls or public repeated workloads cannot replace this.
4. Appropriate experimental references for biological validation. The [synthetic checks](DENDRITIC_CONTROLS.md) have a different purpose from the [stopped measured pilots](MEASURED_COHORT.md).
5. Independently calibrated whole-system costs on comparable hosts, accounting for execution, monitoring and uncertainty. [Observer checks](NEC_OBSERVER.md) characterize one measurement design only.

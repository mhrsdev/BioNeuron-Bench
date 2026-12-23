# Development report template

Replace each bracketed field. Do not submit secrets, raw private samples or restricted assets. Use the [machine-readable format](SUBMISSION.md) alongside this narrative.

## Scope

- Model, architecture, developer and immutable source revision [enter]
- Benchmark version, track, scope, hypotheses and primary metric [enter]
- Funding, conflicts, prior tuning and attempts including failures [enter]

## Method

Describe input processing, external memory, trainable state, supervision, pretraining, adaptation, reset and disclosure of all additional models. Identify data provenance, grouping, leakage controls, hardware, numeric precision and synchronization.

## Observations

| Task and level | Seeds and independent units | Status | Raw metric ± sample SD | 95% interval | Cost and units | Evidence |
|---|---|---|---|---|---|---|
| [name] | [count] | [status] | [value] | [limits] | [value] | [digest] |

Use distinct statuses for tested, failed, unsupported, unmeasured and rule violation. Preserve all raw runs. Include learning curves, memory, latency, energy availability and the comparison denominator. Report measured, estimated and unavailable values separately.

## Interpretation

Record weaknesses, sensitivity to normalization, missing evidence, disagreements, replay outcomes and unresolved issues. Provide the external checksum pin, access method for an independent judge, disclosure restrictions and requested review. Leave ranking and eligibility to the judge.

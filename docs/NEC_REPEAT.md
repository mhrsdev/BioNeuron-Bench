# CX3 · Repeatability of an edited custom adapter

Development registration. [CX2](NEC_CUSTOM.md) regenerates reports from each event log. Timing and sampled resident memory vary, so two fresh reports can differ even when their recorded behavior is identical. This companion diagnostic compares recorded behavior after independently verifying both complete local runs. No change to CX2, D2, released scoring or eligibility.

## Fixed experiment

Use the new package from a clean installation, a fresh local working directory and the [CX2 trusted script workflow](NEC_CUSTOM.md). Export one example. Replace the one substantive confidence expression `float((1 + abs(value))/2)` by the constant `0.75`, then inspect before executing. This demonstrates a participant edit and makes the instructional example distinct. No optimization or claim of improved calibration. Keep abstention confidence zero and leave all other semantics intact.

Run that edited script twice from fresh processes under the same installation on CPU. One numerical thread, no network during evaluation, no more than 240 seconds per invocation. Each run uses the entire fixed development panel of 20 worlds × seven arms × five stages. No tuning, exclusions or sealed data. Compare once using the new command. CI may reproduce. Publish only a compact outcome with linked digests and retain full logs locally.

## Acceptance

* Both runs must independently pass CX2 verification using the same source bytes. This includes MD1 replay and regenerating JSON, CSV, HTML and Markdown reports byte for byte within each run.
* Require different run directories and distinct trace digests, matching evaluator package, declaration and recorded platform. Reject duplicates, missing evidence or invalid evidence. Distinct timings do not authenticate independent execution.
* Require the exact event schema. Check cumulative and last-32 solvable accuracy, anchor retention, running latency, state and resource fields. Keep unavailable energy and device bytes null. Compare canonical event records in order after removing **only** `duration_ms`, `latency_ms` and `ram_bytes`. Retain wall times and memory observations in original reports. Compare signed effects and per-stage statistics excluding machine-dependent wall time and RSS. A behavioral difference is a failed repeatability check even at equal aggregate accuracy.
* Exercise adverse off-panel fixtures for omitted or malformed fields, duplicate receipts, mismatched decisions and total-vs-window counter discrepancies. Report discrepancy coordinates without echoing model-supplied action text. No submitted source execution during comparison. These checks assume trusted programs and stable folders. They cannot attest physical work, concealed state, identity, statistical generalization or independence. No BNS points or official status.

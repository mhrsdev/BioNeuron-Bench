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

## Reproduce with two local runs

Install [the locked development source](https://github.com/mhrsdev/BioNeuron-Bench/commit/b656b22ec123c414bb5d2fd4eae871aaf2bfb7bb) in a new environment as in [the CX2 installation instructions](NEC_CUSTOM.md), using **b656b22ec123c414bb5d2fd4eae871aaf2bfb7bb** in the archive URL. Work outside the checkout. The code compares runs of your own trusted local model without importing it during verification. This intentionally deterministic workflow cannot establish repeatability for a stochastic learner unless its initialization and random streams are controlled.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -B -m bioneuron_bench.nec_custom init learner.py
# Make the one confidence edit above with a text editor. Review the complete script.
python -I -B learner.py --out first
python -I -B learner.py --out second
python -I -B -m bioneuron_bench.nec_repeat first second --source learner.py --out repeat.json
```

Keep the two complete directories unchanged and choose a **new** JSON output path outside both. The comparator rechecks rendered reports within each run. It compares exact semantic tick values across runs, including per-decision confidence, correctness, resource budget, operations and declared change magnitudes. The stage summary comparison uses the NEC metrics only and removes `wall_ms`, `rest_ms` and `rss`. Each original report retains those measurements. Neither digest is a hash of full hidden learner state. A program can reach the same observations with different unrecorded internal states.

| Exit | Interpretation |
|---|---|
| 0 | Valid comparison and identical recorded behavior. |
| 1 | Valid comparison but unequal behavior or summaries. Check `rows.first` for the first divergent world, arm, tick and changed fields. |
| 2 | Invalid or incompatible evidence or command. No comparison is awarded. |

Empty or incomplete source files do not verify against a real run. A source digest is an identity check on bytes, never a safety scan. Only execute code you trust. A copied run with identical log hash fails even under a new path. Different timing fields alone cannot prove that two programs actually ran.

## Installed result

The [comparison receipt](nec-custom-example/repeat.json) records **zero differences in 257,380 paired ticks** over 20 public worlds, seven arms and five stages. Both primary signed diagnostics were 0.24878 [0.24176, 0.25589]. Each run regenerated its own JSON, CSV, HTML and Markdown reports byte for byte. The full logs had different digests, as expected with volatile timing and memory observations. Both comparisons of the identical semantic projections gave SHA256 `00677cb5aee3605919caf587f4abd7877121e8c0b14c22bebd75ad0559fc4509`.

The two processes used a freshly installed Windows wheel with SHA256 `449b1e3bbe3feec85200bd13d654450c07159795f9afa37fac6afd128b7b50ba`. The edited learner hash was `7bf38c0242021852cb15dbf6c56ac185e33cb0e0f3e6a5023a29328331a09c59`. The package digest in the receipt covers the shared CX2 evaluator, not the CX3 comparator. The pinned source revision above supplies the latter. Other files in the example folder describe the **unedited** CX2 example and must not be combined with this receipt. Full traces remain local. The example supports exact repeatability for this installation and script only. Official scoring remains unavailable.

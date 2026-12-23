# BNS13-D1 evidence and replay guide

[Design and weights](BNS13_PROTOCOL.md) · [Arithmetic](../bioneuron_bench/bns13.py) · [Report tool](../bioneuron_bench/bns13_report.py) · [Tests](../tests/test_bns13.py)

D1 is a research proposal, separate from every released score and earlier envelope. It cannot issue official points, authenticate a judge, assign a leaderboard position or verify a hidden run. A self-generated synthetic example is for format and arithmetic testing only. Do not publish secrets, future examples, personal identifiers, private machine names or private model material in the input or output.

## Eligibility policy

Grand uses one uninterrupted trajectory of 12,000 scored decisions per replicate, 1,000 per level. Store one independently reviewed row per level. Use the raw transition ledger to confirm continuity before generating the external receipt. Averages of isolated capabilities cannot populate that cell. Fixed-count balanced class quotas are allowed only for feedback-free scored probes, such as immediate and final continual recall, held-out joint crosses and waveform panels. No learner receives a finite balanced answer inventory during feedback. These interpretations clarify the [preregistered design](BNS13_PROTOCOL.md).

One comparison stratum requires identical class, test definitions, pretraining and external-resource policy, precision, hardware, clock and budget, exposure schedule, teacher policy, preprocessing scope, task set and seed commitments. Separately disclose program-specific handling. The same task score can describe different prior knowledge or access to indexed storage. Class profiles include single_neuron, network, biophysical and general. A candidate is never copied into other classes. A single-neuron profile requires exactly one declared neuron, plus independent review of all reported pathways and helpers. Classes do not waive full coverage. A broad application profile may be unable to supply biological recordings. It then has no complete candidate. Report the available category diagnostics with limitations.

## Inputs

1. The judge runs `python -m bioneuron_bench.bns13_report reference reference.json`. This creates canonical ASCII JSON with sorted keys, compact separators, no trailing newline, 2,220 required cell specifications and SHA-256 `4ca953ec91accd825fe265103a61b7efd4a48eeeed7f593230f35f77cc2de427`. Do not accept a participant-supplied grid. The application recomputes k and every exposure from the built-in inventory.
2. Before observations, separately retain the [precommit](../bioneuron_bench/schemas/bns13-precommit.schema.json). Bind the model, machine, profile, fixed reference, seed, split and exact protocol commitments outside any participant process. Keep future evaluation material inaccessible. Matching hashes alone cannot prove independent seed ownership or chronology.
3. Create a [submission](../bioneuron_bench/schemas/bns13-submission.schema.json) with required metadata and rows. The evaluator must separately verify the complete raw trial logs, conditional class probabilities, costs, hardware, memory and training history, specimen independence, explicit clocks, class eligibility and scientific prerequisites. Each unique receipt identifies that cell's independent raw evidence. Include every failure or timeout. Keep incomplete rows as unsupported, untested, failed or timeout with null raw. Use distinct receipts for failures if present.
4. An independent evaluator constructs a [review](../bioneuron_bench/schemas/bns13-review.schema.json) binding the complete submitted JSON, its metadata, the precommit, the fixed reference and each tested receipt to the exact canonical row digest. Keep it on a separate trusted path. Content digests use Python json.dumps with sort_keys=True, ensure_ascii=True, separators=(',',':') and allow_nan=False. Duplicate JSON keys are invalid. Review status in a participant report alone is insufficient. In-process Python is trusted. This tool cannot protect against an adversary submitting a forged input and a matching self-issued review.

Each tested row has category, test, level 1–12, replicate 0–4, status, receipt and raw. Always supply raw.count and the exact tasks, facts, base_size and size fields if present in the specification. Supply total integer correct for classification. Waveform requires the six integer counts (in prefix order) instead. Include only the additional fields below.

| Endpoint | Additional raw fields |
|---|---|
| voltage and spines | rmse_mv |
| events | tp, fp, fn |
| ready and update | ms |
| sustained | rate |
| inference and learning | bytes, operations, mj |
| width and horizon | base_bytes, bytes, base_rate, rate |

Time is measured in milliseconds, rate in complete examples per second, energy in millijoules per measured operation. Complete metadata includes six measured modes, latency percentiles, energy, resident and device memory, declared capacity, learning and forgetting fractions, errors and limitations. Use null for unavailable observations, empty overclock rows for unsupported operating modes and preserve failures. Missing mandatory records block eligibility. A CPU-only device can have zero or null VRAM. Treat the byte budget as combined RAM and VRAM here. Budget policy must separately fix measurement windows, accounting and scope. A repeated or estimated operation count cannot substitute for an audit.

## Reproduce and validate

Start from the installed source checkout. Use a new destination for each export.

```sh
python -m bioneuron_bench.bns13_report fixture sample
python -m bioneuron_bench.bns13_report verify sample --precommit sample/precommit.json --review sample/review.json
python -m bioneuron_bench.bns13_report export replay --submission sample/submission.json --precommit sample/precommit.json --review sample/review.json
```

The example is synthetic. Its generated precommit and review demonstrate syntax only. The numerical fields of the [result](../bioneuron_bench/schemas/bns13-result.schema.json) are independently recalculated from the submitted rows for replay. Verify requires byte agreement on the JSON, CSV, Markdown, HTML and canonical submission. No executable content is needed. The additional fixture sensitivity table is outside this receipt. The CSV uses section, entry, value_json and includes evidence rows. The human-readable files retain embedded metadata, category and domain values and every level's signed mean. Class breakdowns are null where untested. Inspect missing, blockers, coverage and raw statuses before interpreting points. No official score can be returned.

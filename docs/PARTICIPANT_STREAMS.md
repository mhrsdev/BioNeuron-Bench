# CX5 · Trusted streaming adapters in the participant CLI

Development registration. Extend [CX4](PARTICIPANT.md) with a separate command group. Keep the earlier command bodies and evidence intact. This is a reproducibility workflow for [TS2](TEMPORAL_STREAM.md) and [AS1](AUTONOMOUS_SEQUENCE.md). No eligibility, combined score, timing comparison, external dependency discovery or untrusted program execution.

* Expose the full TS2 grid (two tracks × 12 levels × five worlds) and AS1 grid (two conditions × 12 levels × five worlds). One model instance per uninterrupted trajectory, never reset within it. Use the original generators and scorers for measurement and data-only replay. No model sees world seeds, future symbols, private labels or intervention through a model name.
* Reuse the TS2 exact ring, given its delay and formula. AS1 uses the past empirical mode for each ordered pair, with exact alignment and relevant positions supplied by its design. It sees only the current symbol after initialization. Use the same within-permutation forecast as the AS1 ordered control. State charges report persistent slotted storage and owned arrays plus charged integers. They are declarations without physical verification.
* The participant supplies trusted factories directly. Constructors can decline a capability with Unsupported. Represent the unavailable outcome and counts by nulls plus explicit status. No skipping after a stream begins. Reject invalid symbols, state charges, interrupted records, missing files, altered reports and changed source before accepting replay. Never invoke participant code in verification. Log every decision including warm and terminal calls and initial and post-call charges. Compare typed exposure, decision hashes and corrected replay counts. Clearly separate all-transition, response and filler counts, and always disclose the driven input versus the raw-symbol and alignment priors.
* Install the reviewed wheel in a fresh directory. Run built-in and inspected starter paths, verify each through the CLI, and check byte equality for JSON, CSV, Markdown and HTML. Also run and verify one intentional omission of AS1 through the starter's documented factory decline. Retain only local output and publish a concise summary. One CPU thread per command, no more than 120 seconds each. Source and tests reviewed before the full run. CI may repeat. Update only the evaluator fingerprint. No changes to the earlier deterministic measurement files or coverage assessments.

## Run a complete example

Install the [frozen source](https://github.com/mhrsdev/BioNeuron-Bench/tree/ca4f4fd30023c642f7432a2f9e5d20d2ebc3d51e) with `python -m pip install .` in a fresh Python 3.12 virtual environment. Work outside the checkout after installation. Choose a new output path for each run.

```sh
python -I -B -m bioneuron_bench.participant streams demo demo
python -I -B -m bioneuron_bench.participant streams verify demo
```

Read `demo/index.html` or `demo/report.md`. The world records are in `demo/cells.csv`. Keep all three with `demo/results.json` unchanged for verification. Each track has a separate denominator.

### Trusted local program

```sh
python -I -B -m bioneuron_bench.participant streams init learner.py
```

Inspect this script. Supply your own factories in it if desired. Use only code you trust. Running a local program is not sandboxed.

* The first factory receives `(track, lag)`. Its TS2 method `step(symbol, innovation)` receives None for the second argument except during scored driven-sequence calls. The example applies the known lag rule without learning it.
* The second factory receives the number of groups. Its AS1 method `step(symbol)` sees only one symbol. The fixed versus fresh condition is withheld. The example assumes aligned packets and two specific positions, then updates a table on observing the response. There is no response marker, but the public timing makes the scoring positions inferable.
* Return an integer 0–3 for every call including terminal guesses. Provide a pure `bytes()` returning a positive integer below 2^53 for owned persistent state. Document auxiliary memory. The sample ring charges its slotted object, two integer fields at 28 bytes each and a bytearray. The ordered model counts its object, five integer fields and a packed array of 64 unsigned integers.
* A factory can decline at construction by raising `bioneuron_bench.api.Unsupported`. A later exception is an error. A group with unavailable worlds shows coverage and dashes instead of averaging successful rows only.

```sh
python -I -B learner.py external
python -I -B -m bioneuron_bench.participant streams verify external --source learner.py
```

For an omission check copy the original starter to `decline.py`. In the call alone change `Driven, Autonomous, source=__file__` to `Driven, Decline, source=__file__`. Leave imports alone.

```sh
python -I -B decline.py omitted
python -I -B -m bioneuron_bench.participant streams verify omitted --source decline.py
```

The JSON ledger for each world contains the guess string in call order and `[repeat_count, declared_bytes]` pairs encoding the initial and every post-call charge. Unsupported rows have null ledgers. Verification regenerates exposures and reports. The local script is only read as bytes. This cannot authenticate program execution, memory claims, physical isolation or hidden state. Retain the exact package and script to reproduce a receipt.

### Installed wheel check

[Registration](https://github.com/mhrsdev/BioNeuron-Bench/blob/23ca173bd3815089515c330fe008f323e6e167c6/docs/PARTICIPANT_STREAMS.md) · [evaluator](https://github.com/mhrsdev/BioNeuron-Bench/blob/ca4f4fd30023c642f7432a2f9e5d20d2ebc3d51e/bioneuron_bench/participant_streams.py)

A clean Windows installation reproduced the four files byte-for-byte between demo and explicitly invoked starter. Both verifications returned canonical digest `bc92192e8b04f0eaaac719789b5702eb5e4fd1cff29b2d9999ac2d4ce287c232`. This is one model implementation on identical data.

| Panel | Mode | Requested or critical | Filler | All transitions | Declared peak bytes |
|---|---|---:|---:|---:|---:|
| TS2 | Temporal | 60,000 / 60,000 | N/A | N/A | 171–322 |
| TS2 | Driven sequence | 60,000 / 60,000 | N/A | N/A | 171–322 |
| AS1 | Fixed rule | 14,640 / 15,360 | 239,889 / 460,740 | 254,529 / 476,100 | 556 |
| AS1 | Fresh response | 3,805 / 15,360 | 239,889 / 460,740 | 243,694 / 476,100 | 556 |

The full example recorded 1,076,990 calls across 240 trajectories. The omission check retained 120 TS2 trajectories and marked 120 AS1 rows unsupported. It verified with digest `0a93cf8ab836a5d74dc6a2426f6bbc0bd5bf0d91e2081eb88f970d1d0833039e`.

| File | Demo and external SHA-256 |
|---|---|
| cells.csv | `cfe9f98179f92696355883b2f16457110ce695d77717b7cdc8676ee443dfd32d` |
| index.html | `64d21eddb79fef24dacedb6a84e79fa977a9128557f72d34ded66a44c2ab9d05` |
| report.md | `79921441b87783fe8028a9896444ee0b2d6d5917774f5aa90bb278bba7a3998d` |
| results.json | `10d673316906abb3d5678fdae78ea1f4cc855dd6ac0471ad666ac71e42e0be3b` |

The canonical digest excludes the final JSON newline. Object sizes can differ across installations. No inference speed, energy or physical allocation claim is implied.

# CX4 · One trusted workflow for two development panels

For driven and raw-symbol trajectories, see the [streaming companion](PARTICIPANT_STREAMS.md). Use each guide’s pinned source for its original evidence.

Development registration. [CR1](CAUSAL_WORLDS.md) exposes an intervention view and fixed procedures. [HR2](HORIZON_RANDOM.md) exposes a stateful Python callback. The [NEC custom bridge](NEC_CUSTOM.md) serves other observations and cannot adjudicate these responses. CX4 will reuse the original exposure generators, HR2 response checks and existing file guards. It will produce no new benchmark score, combined accuracy or ranking. Neither exposure generator nor prior evidence changes.

## Clean installation check

* Build a fresh wheel after code review and work outside the checkout. Run the installed demo with one command under isolated Python 3.12 on one CPU thread. Also initialize, inspect and invoke a trusted local starter explicitly, then compare deterministic reports. No network during execution, no plugin discovery, untrusted execution or secret challenges. Allow up to 120 seconds per invocation. Retain local artifacts only. Independently verify against the respective passive CR1 and signed HR2 records. CI may repeat.
* Use the full 12 × 5 × 1,000 scored causal observations and both HR2 schedules at all four loads, five worlds, eight packets per stream. Initialize a stateless-per-case causal adapter for every observation. Return the unchanged current query partner bits with no access to outcomes, hidden graph or trial index. Use the existing signed 120-counter HR2 learner initialized once per stream, no label feedback. Verify the measured passive and signed predictions, no selection by outcome. These public controls are known quantities.
* Support direct caller-supplied trusted Python factories for the same inputs. Enforce domain and source constraints before aggregating. Record scored and unscored decisions, write counts, true-by-predicted confusion, per-cell input and exposure hashes, source bytes digest, package fingerprint and all state samples. The digest binds bytes without authenticating what ran. Adapters report positive persistent bytes at initialization and after every call. Derive peaks and end values directly, distinguish independently reconstructed observations from reported storage, leave unavailable work, warmup, energy and physical memory null. No timing or speed claims.
* JSON includes a complete ordered response and charge ledger. CSV contains the numerical rows. HTML and Markdown give accessible summaries with separate domain and schedule denominators. All four explicitly mark ineligibility. Reconstruct each exposure and every deterministic report from the static JSON ledger without invoking participant code. Reject missing or altered files, malformed records, stale source, unsupported hit claims or size errors. Verify a CLI completion path and adverse fixtures before the clean run.
* Keep this integration outside the D1 comparison. A full run of these two diagnostic panels leaves the release blockers intact. Preserve the historical receipts and update only the evaluator fingerprint.

## Run both panels

Install a reviewed checkout of the [frozen CX4 source](https://github.com/mhrsdev/BioNeuron-Bench/tree/7878e698c116b0c89b3fcfe3c147b9a7387f67e2) in a fresh virtual environment. From the checkout root, install with `python -m pip install .`. Work outside that root afterward. No optional extras are required. With the environment active, this single command runs both panels in a new directory.

```sh
python -I -B -m bioneuron_bench.participant demo demo
```

Open `demo/index.html` locally for a readable report or `demo/report.md` for plain text. Use `demo/cells.csv` to compare individual worlds, and `demo/results.json` for the replay ledger. Keep the four files together and unchanged. Verify with the same installed revision.

```sh
python -I -B -m bioneuron_bench.participant verify demo
```

### Supply your own trusted model

```sh
python -I -B -m bioneuron_bench.participant init learner.py
```

Read the script. Replace the two imported factories with your own implementations in this file. Run only code you trust, with a new results path.

```sh
python -I -B learner.py external
python -I -B -m bioneuron_bench.participant verify external --source learner.py
```

* **First factory** takes no arguments. It returns a new instance for each independent CR1 observation. Its `predict(view)` returns a Python integer 0–3. The immutable view is `(calibration, current, requests)` as specified in [CR1](CAUSAL_WORLDS.md). Only visible before/after observations are supplied. The first requested partner is the more significant output bit. This track provides no teaching labels.
* **Second factory** receives K once per stream. The object persists over all eight packets and accepts `write(key, value)` returning None and `read(key)` returning `(prediction, None)` under the default `lookup="none"`. Use integers, never booleans or floats. For pure lookup only, set `lookup="full"` to claim last-K retention or `lookup="capped"` for the last min(K,128) keys. In these cases a hit must return the inserted value and its global zero-based write ordinal, and a miss returns `(0, None)`. Every read is checked before any scored subset is selected for reporting. The adapter gets no marker for scored probes.
* Both instances implement `bytes()` returning one positive integer below 2^53. Report current persistent footprint including all model-owned arrays, auxiliary stores and bookkeeping, with shared allocations counted once. Explain your convention in the source. The provided stateless causal model reports the slotted object shell. The streaming learner reports that object plus its signed array via getsizeof. Temporary working sets and interpreter overhead are outside those examples. `bytes()` should be pure. The adapter should never persist information outside the declared instance.

### Replay contract

In JSON, `ledger[i]` corresponds to `rows[i]`. CR1 stores one `[initial_bytes, prediction, final_bytes]` per independent case. HR2 stores `[initial_bytes]`, then one `[bytes]` per write or `[prediction, source_or_null, bytes]` per read in chronological order. Peak means the highest such sample. Final means the last sample, not a sum across resets. The ledger does not measure unsampled peaks. The HR2 exposure includes scored position, age and slot distributions and an ordered hash of the full probe schedule, including unscored slots. CR1 input and prediction hashes follow the public serialization in its module, with one scalar prediction instead of a vector of controls.

Verification reads the source as bytes only. It regenerates all inputs, labels and schedules and recomputes statistics and report contents from the recorded responses without invoking either factory. A digest binds the exact starter or named local script, another the SC1 package lock. The demo's source identity is that of the starter configured with the same built-ins. Keep external dependencies pinned separately. The development harness cannot authenticate identity, inspect unreported storage, prevent a program reading evaluator internals, detect a coherently fabricated ledger or establish physical resource use. Independent isolation and judgment remain necessary.

### Installed example

[Registration](https://github.com/mhrsdev/BioNeuron-Bench/blob/216de79188f086ffaeac4bc3943b492eb406fc70/docs/PARTICIPANT.md) · [source](https://github.com/mhrsdev/BioNeuron-Bench/blob/7878e698c116b0c89b3fcfe3c147b9a7387f67e2/bioneuron_bench/participant.py)

A fresh offline wheel installation on 64-bit Windows under Python 3.12 reproduced all four files exactly across the built-in command and the unmodified reviewed starter. Both data-only verifications passed. These runs use the same code and inputs. Their agreement tests integration, not independent model performance.

| Panel | Scored | Correct | Declared peak bytes | Hits |
|---|---:|---:|---:|---|
| Causal, passive partner copy | 60,000 | 14,914 | 32 | Unavailable |
| Memory, ordered, signed counters | 20,000 | 8,529 | 240 | Unavailable |
| Memory, random, signed counters | 20,000 | 8,996 | 240 | Unavailable |

The causal adapter created 60,000 instances with an explicit initial and final byte report. The streaming adapter created 40 instances and recorded 76,800 writes and 80,000 reads, of which 40,000 were scored. The matching input hashes and response checks are reproducibility evidence. These counters have no key table. Do not interpret a correct prediction as retrieval from a particular write.

The canonical JSON digest printed by both verification commands was `a48ccc0b46ce48e0dffa7e545736aa2f2de6e97491dac7d6b813f18e1e077d6f`. The JSON file also contains a final newline. These file SHA-256 values apply to that installation. Python object size, source edits or an updated package fingerprint may change them.

| File | SHA-256 |
|---|---|
| results.json | `ed2d2cf61c4e63f0de391b1c14f6d17955cb2bccfc190c21df897cb92dd62b5d` |
| cells.csv | `6e8f376499076ff20b63c684551547857d9d060c2cb443332be8941036ad8c81` |
| index.html | `0240df7ab87779b986a17b3dd6ff331ac6162f776173b81f28e81ecce84a0772` |
| report.md | `2d8bb2a6ee09fc44feb3ac447464ae920c9c4e6a88e729b48e291f1ca822c365` |

# CX8 • Participant continual learning

## Development contract

This trusted local adapter reuses the exact public [CL1 edit](CONTINUAL_EDIT.md) and [CL2 induction](CONTINUAL_INDUCTION.md) event generators, with their disclosed structural priors and public seeds. No data acquisition, hidden worlds, combined score, ranking or additional official coverage. Existing reference panels stay unchanged. The variant below permits explicit per-decision abstention even for CL1. Keep that distinction in any comparison.

### Exposure and declarations

Test one participant at sizes 10, 100 and 1,000 on worlds 0…19, both CL1 change and sham and all four CL2 crossed demonstration and revision conditions. Start a fresh model per lifetime via a trusted factory receiving only the protocol name and the protocol's constant initialization seed. Neither the condition nor the world, task count, phase, answer or future observation is passed at prediction. Use the same 24N prediction calls and 16N (CL1) or 17N (CL2) feedback calls as the registered streams. Scoring and committing each action precedes release of any current label.

The participant returns a built-in integer 0…7 or None at prediction. None means an explicit abstention. The factory may instead raise Unsupported before a lifetime, equivalent to declining all scheduled decisions in that lifetime without running them. All other errors abort. A participant reports its compact payload size in bytes after each event. Record only the declared maximum for the lifetime. This estimate excludes interpreter and hardware overhead and cannot be independently verified.

### Evidence and coverage

Preserve one byte per decision (255 for abstentions) as canonical base64, the released-input digest, trial identity, calls and peak declaration. No performance-dependent exclusions, interpolation, script execution in verification, or substitution of missing scores. During replay regenerate every supported event, recheck bounded lengths and types, and recompute all phase totals and four exports offline from decisions. A declined lifetime has a required explicit record. Reject missing, extra, reordered, malformed or stale evidence. This verifies arithmetic and file binding only. A malicious author could substitute a consistent trace. Runtime behavior, hidden state and actual learning are unauthenticated.

For each protocol × size × condition × phase, count tested lifetimes out of 20. If fewer than 20 tested, mark partial or unsupported and suppress performance. Otherwise publish correct, scheduled, answered and abstained counts plus correct/scheduled, answered/scheduled and correct/answered. The last is unavailable with no answers. An all-abstaining participant has complete execution coverage, zero unconditional success and zero answer coverage. An unsupported one has no success or answer rate. Keep unaffected, revised and delayed probes distinct. The [CX7 index](PARTICIPANT_SUMMARY.md) includes CX8 only on explicit custom inclusion, preserving the original four-track layout for other bundles.

### Frozen smoke

The new starter admits the first 128 distinct tasks in a lifetime on first authorized feedback. It uses CL1 family or CL2 selector only on admitted keys, returning None for unadmitted predictions. Once full, no eviction or further admission. It charges four bytes per admitted key in addition to each reference payload. Its fixed limit is a demonstration of incomplete response coverage, without tuning. It is a known-family lookup procedure. This policy differs from CL1 and CL2 collision caches.

After independent source lock, run one fresh installed trusted starter only. Validate the same stored decisions via CX8 and the custom CX7 workflow, never rerunning the participant. Each process is limited to one numerical thread and 240 s. Test partial support, all abstentions, constructor rejection, invalid answer/type, truncated records, source binding and altered evidence with small fixtures. Keep prior reference results intact. Retain the raw receipts locally and publish only reviewed aggregate summaries.

## Reproduce from a clean install

Run outside the checkout after installing this revision. Use a fresh directory and one numerical thread per process. Initialize a script, then read it. Replace the factory only with an implementation you have inspected. Do not run code from unknown submissions.

```sh
python -I -B -m bioneuron_bench.participant continual init learner.py
```

After review, create a fresh bundle, run the participant once and verify it. The following example uses one self-contained script for both the declared source and adapter roles. If they differ, supply the actual two files as described in [CX7](PARTICIPANT_SUMMARY.md).

```sh
mkdir bundle
python -I -B learner.py bundle/cx8
python -I -B -m bioneuron_bench.participant continual verify bundle/cx8 --source learner.py
python -I -B -c "import shutil; shutil.copyfile('learner.py','bundle/cx8.py'); shutil.copyfile('learner.py','bundle/model.py')"
python -I -B -m bioneuron_bench.participant summary pin bundle plan.json --model Admitted --version v128
python -I -B -m bioneuron_bench.participant summary build bundle plan.json out
python -I -B -m bioneuron_bench.participant summary verify bundle plan.json out
```

The last two commands must print the same digest as each other. They verify the original CX8 report offline. No additional calls to the participant are made. Open `bundle/cx8/index.html` for a single track and `out/index.html` for all included tracks. Each directory also contains `cells.csv`, `report.md` and `results.json`. The local CX8 JSON includes the full decision ledger. Keep it local.

A factory receives `("CL1", 17001)` or `("CL2", 17002)`. Return an object implementing `predict(x)`, `learn(x, label)` and `payload_bytes()`, with x an immutable triple of integer task key, row and column. Only released labels trigger learning. To decline a whole lifetime at construction, raise `bioneuron_bench.api.Unsupported`. Returning None from predict records an abstention and the stream continues, including any scheduled teaching call. Individual phase definitions are in the linked protocols. CX7 labels each row by condition and phase, with setting equal to the task count. Treat submitted code as trusted only after review. The local process does not isolate the model from the evaluator.

## Installed example

The isolated installation used source `19520a190d821fe69ebee412c789903c0d1421fe` after protocol `cb19525cb27ce66be960563452e9f6cb163165f5`. During off-panel checks, a reordered unsupported record initially raised a missing-field exception. Validation now rejects it explicitly before decoding a tape. All five CX8 tests, six prior index checks and four scope checks passed before the measured run.

One reviewed starter execution completed 360 lifetimes with 3,196,800 decisions and 2,220,000 authorized feedback calls. Replaying those decisions produced 180 phase summaries. The integrated index included those 180 rows plus four absent tracks. These are repeated public workloads, not 180 independent experiments.

At 1,000 tasks the late affected queries illustrate why the denominators matter. Each row below includes all 20 worlds.

| Condition | Scheduled | Answered | Abstained | Correct | Success | Answer coverage | Conditional correctness |
|---|---:|---:|---:|---:|---:|---:|---:|
| CL1 change | 20,000 | 2,560 | 17,440 | 2,560 | 12.8% | 12.8% | 100% |
| CL2 informative change | 20,000 | 2,560 | 17,440 | 2,560 | 12.8% | 12.8% | 100% |
| CL2 decoy change | 20,000 | 0 | 20,000 | 0 | 0% | 0% | Unavailable |

The first two rows reflect the fixed admission rule. Only 128 of every 1,000 task keys enter the store. The decoy leaves the applicable law ambiguous, including for admitted tasks. No unsupported lifetime occurred. These examples demonstrate accounting for abstentions. The known rule family and admission policy prevent claims of learned general ability or a new reference comparison.

| Evidence | Digest |
|---|---|
| Trusted starter SHA-256 | `69a3532d967d545f870b90977ae264696931e69472f70b18bbcb54472ee97e73` |
| Participant run and verification | `7b67c177f5c42ed5e942f22043463bea0cce878f98c951f19752469605f27e06` |
| Index pin | `3ee56fd36dcdde9fb21536a5b6b84dd6eaf470cbc6d2e4d73b2d5c670fa933a0` |
| Index build and verification | `eac02b04f330de1bc755773e506d9b28cf78062119897ddb1da4cdb361f4ea42` |

This run used the specified installed package fingerprint. Different revisions may produce different digests. No scores or official coverage were added.

[Independent starter check](../audit/participant_continual.py) reconstructs both streams directly from the registered latent draws. With the original work directory containing `bundle/cx8`, `plan.json` and `out`, run `python -I -B audit/participant_continual.py WORK_DIR` from the checkout. It checks the admitted-128 example specifically, without executing any participant code.

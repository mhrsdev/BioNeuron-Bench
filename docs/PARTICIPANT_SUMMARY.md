# CX7 • Participant evidence index

## Registered development scope

[Studio](STUDIO.md) handles manual, imported, X1a, candidate BNS and NEC-D1 results. This index instead reuses offline verifiers for [CX2](NEC_CUSTOM.md), [CX4](PARTICIPANT.md), [CX5](PARTICIPANT_STREAMS.md) and [CX6](PARTICIPANT_PAIRS.md). CX3 compares two CX2 repetitions, so does not create an additional track. One model declaration may cover any nonempty subset. No ranking, score combination, implicit script import, release credit or identity attestation.

A fixed bundle contains only selected report directories named `cx2`, `cx4`, `cx5`, `cx6`. In custom mode, also include the common model file `model.py` and each corresponding local adapter source `cx2.py` etc. Require a model ID and version using simple ASCII tokens. Reference mode uses a reserved demonstration identity, no scripts and no CX2. The references are separate controls. Do not describe them as one trained model.

Pin the exact package scope, track inventory, hashes of common model source and per-track entry scripts, and digests of original report contents in one local declaration before building. A pin records existing evidence and does not independently validate it. Building or verifying must compare the entire pin and invoke the original verifier per included track. CX2 uses its own evaluator manifest. CX4–6 require the same installed scope as the current release lock. CX6 additionally requires the original input route at verification time. Reject changed bindings, incomplete tracks, mixed declarations and unsupported protocol names. Never execute submitted code. Stable folders and unmodified software are assumed. A digest does not prove weights, authorship, independence, which code ran or whether a wrapper uses the declared model.

Distinguish absent tracks from unsupported and partial coverage. Report CX2 as one full-panel replay with its own signed descriptive result. Report separate CR1 levels and HR2 schedules and occupancies, TS2 driven tracks and AS1 fixed and fresh tracks by level over five public worlds, and each CX6 prefix and mask. Report complete-cell counts only where all expected trials are tested. AS1 uses critical positions for its headline count. Distinct denominators and evidence strengths must remain visible. Fail closed on any invalid included evidence. Reproduce deterministic JSON, CSV, Markdown and HTML reports with no new score or submitted paths.

Test malformed and missing input, declaration and source changes, evidence corruption, omitted status, mixed modes and output drift with small fixtures. After source lock and CPU release use a fresh installed wheel for built-in CX4, CX5 and CX6 public demos only. Use the approved AV2 inputs without new data. Verify one index containing these three tracks and an absent CX2. Test the custom route separately on the retained CX2 demonstration with its original script without fresh inference. One numerical thread, 240 seconds maximum per command. No retries for performance. Never execute scripts from a submitted bundle.

## Quick start

The registered scope above describes the original four tracks. Later development builds also accept [CX8 continual reports](PARTICIPANT_CONTINUAL.md) in custom mode. The reference demo uses CX4, CX5 and optionally CX6. Use the [development installation](../README.md) and retain the [evaluator fingerprint](BUILD_IDENTITY.md).

Use the same fresh installation for creating all demo reports and building the summary. Run from a separate empty work directory. This example needs no data downloads. It runs the [causal and horizon](PARTICIPANT.md) and [streaming](PARTICIPANT_STREAMS.md) demos.

```sh
mkdir bundle
python -I -B -m bioneuron_bench.participant demo bundle/cx4
python -I -B -m bioneuron_bench.participant streams demo bundle/cx5
python -I -B -m bioneuron_bench.participant summary pin bundle plan.json --model reference-suite --version CX7-v1
python -I -B -m bioneuron_bench.participant summary build bundle plan.json out
python -I -B -m bioneuron_bench.participant summary verify bundle plan.json out
```

Open `out/index.html` offline. For machine use, `results.json` carries plan, digest, evidence details and coverage rows. `cells.csv` carries model/version, mode, pin and separate denominators. `report.md` mirrors the coverage table. Build and verify print the same digest when replay succeeds. Preserve the pin hash independently before sharing. A party who changes all evidence can also replace a local pin.

To include [agreement](PARTICIPANT_PAIRS.md), add `python -I -B -m bioneuron_bench.participant pairs demo bundle/cx6 --local inputs` **before** pinning. Then add `--local inputs` to both build and verify. For AV2 use `--av2 mini.zip digits agreement-input.json` in all three places instead. Keep raw inputs outside the bundle. Do not upload participant code or personal data as part of a summary.

### Custom model

Use a fresh bundle and place your common implementation in `model.py`. Place each selected report in a directory named for the track (`cx2/`, `cx4/`, `cx5/`, `cx6/` or `cx8/`). Beside each directory, include the exact script used for that track with the same stem, for example `cx8.py` beside `cx8/`. If a single file implements the model and adapter, make byte-identical regular copies for both roles. No symbolic or hard links. The directory must contain nothing else.

Replace `--model reference-suite --version CX7-v1` by your own identifier and version, such as `--model ExampleModel --version v3.2`. Use up to 64 ASCII letters, digits, periods, underscores or hyphens, beginning with a letter or digit. Track model-specific dependencies and weights separately. Unedited starters can share the built-in template digest. A declared mode records file inventory and intent. It cannot establish which code ran.

Before pinning, a missing directory means absent. After pinning, deleting a declared directory invalidates the bundle. CX7 omits the CX8 row entirely when absent. The [scope report](PARTICIPANT_SCOPE.md) displays all five track statuses. Partial and unsupported conditions retain tested and expected counts but leave performance blank. Abstaining in a tested CX8 lifetime still counts as participation. Conditional accuracy is undefined when no answer was given. No figure pools across tracks, levels or evidence types. When verification changes, regenerate affected reports under one installation or keep separate summaries.

## Installed smoke record

The plan was registered at `27621cede97e029566a44977e45e48a96404767c`. The isolated installation used `66fcdcedb753ca53d7f95099837129bade6cb4fd`. All four exports reproduced exactly on verification in each case.

| Bundle | CX2 | CX4 | CX5 | CX6 |
|---|---|---|---|---|
| Reference suite | Absent | 12 causal settings and 8 horizon settings | 24 driven settings and 24 autonomous settings | 6 prefixes × 4 masks |
| Retained custom starter | One verified five-stage panel | Absent | Absent | Absent |

The reference index includes **92 tested settings**, with five worlds per causal, horizon and sequence setting and one crossed evaluation per prefix and mask. These settings overlap and have very different evidence, exposures and denominators. Their count is a coverage description. It carries no score weight.

The second index reused the original CX2 report and byte-identical copies of its starter for both script roles, under `HistoricalStarter` version `CX2`. No model was run for that case. The verifier reproduced the local primary signed quantity of 0.247877 from the original trace. This check supplies no evidence that either profile implements a single cross-task model.

| Profile | Pin digest | Build and verification digest |
|---|---|---|
| Reference | `a4826f65502c4ca960af0ce3c10f4fa8f035400af2aea5f784049e0b9c676af5` | `750ae37210ee2ea1ac1ec2cd27f6012c35104d211ed5b222375addf3a516ac7d` |
| Custom | `ff14e87851a29a0fc8177679aeb3ca11f5a61577fe7fb85ca288e4c91536e7c5` | `83cba384033a920d4aa6ba966ebcb1965ffcd3d2627292857224f77f72ad31d9` |

These values refer to the specific installed smoke records. A new timing or trace changes the corresponding digest. The original evidence files were left intact. Independent checks on all 93 reference rows, four custom rows and eight exports used `python -I -B audit/participant_summary.py BUNDLE PLAN OUTPUT` from the checkout.

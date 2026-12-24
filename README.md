# BioNeuron-Bench 1.1.0

**Stable software · provisional scientific scoring · no official ranking**

Install from the reviewed v1.1.0 checkout in a fresh Python 3.12 virtual environment. The reports work offline and require no downloaded datasets.

```sh
python -m pip install ".[gate]"
bioneuron-bench --version
bioneuron-bench evaluate --out suite
bioneuron-bench replay suite
```

Open `suite/index.html` for the charts or use `summary.json`, `scores.csv` and `report.md`. Keep the full directory. The reference run executes all [five NEC stages](docs/NEC_BNS.md) across 20 worlds and seven arms, including sham, zero and abstention controls. It also runs [causal interventions and randomized recall](docs/PARTICIPANT.md), [four-way temporal order and autonomous forecasting](docs/PARTICIPANT_STREAMS.md) and [continual edits and induction](docs/PARTICIPANT_CONTINUAL.md). Each linked report identifies its own reference procedure. Their results cannot be pooled as one participant or substituted for missing category scores. Replay validates recorded evidence without executing the saved learner.

### New in 1.1.0

Open `suite/stress/index.html` for 20 paired worlds with memory, generalization, transfer, reasoning and shortcut controls. The [Allen and public challenges guide](docs/ALLEN_PUBLIC.md) documents the adapters, source comparison, and local `allen-export` and `allen-score` commands for trusted current-clamp files. Install `.[measured]` for that optional path. Credit to Yasin for contributing the research fork that motivated these checks. The package includes no recordings or external model binaries.

### Score a complete reviewed submission

```sh
bioneuron-bench score --bundle reviewed --trust trust.json --pin "$TRUST_SHA256" --out provisional
```

Use the [RG1 inventory and independently obtained trust pin](docs/NEC_RELEASE_GATE.md) with review scope. The command checks signatures, commitments, complete D1 evidence, D2 panel and memory disclosure, and replays the NEC trace before calculating a **provisional** score. It rejects fixtures and incomplete packets. The [D2 formula](docs/NEC_BNS.md) combines the 12-level Grand Challenge and NEC equally within Grand, applies the weakest-category cap and reports 13 category point totals, domain profiles per 1,000 and a total out of 100,000. The reference command leaves missing scores unavailable. Both paths leave official scores null. Independent adjudication, instrumented energy and scientific approval remain outstanding.

The legacy `run` and `verify` commands retain the historical seven-level diagnostic. The frozen [original alpha](https://github.com/mhrsdev/BioNeuron-Bench/tree/v0.1.0-alpha.1) and [release candidate](https://github.com/mhrsdev/BioNeuron-Bench/tree/v1.0.0-rc.1) remain separately reproducible. Install `.[studio]` for optional visualization tools.

## Additional tools and evidence

After installation, run `python -I -B audit/build_identity.py --checkout .` from the reviewed checkout in your virtual environment. Keep the [build and scope identifiers](docs/BUILD_IDENTITY.md) with your reports. Several development builds share the same version label.

[Run the challenge](docs/NEC_GUIDE.md) · [Results](docs/NEC_RESULTS.md) · [Independent checks](docs/NEC_AUDIT.md) · [Report Studio](docs/STUDIO.md)

[Find a participant command](docs/PARTICIPANT_COMMANDS.md) by task, including nested commands missing from the top-level help. Run `python -I -B audit/participant_commands.py` in the checkout to list the routes.

[Check an X1a report](docs/X1A_CUSTOM_CHECK.md) without running a participant adapter. The checker flags prediction hashes that cannot be verified because the report omits responses on unscored writes. For a new, trusted run, [record every prediction](docs/X1A_COMPLETE.md) to check the hashes for those cells too.

### Check coverage before comparing results

[Read the scope guide](docs/RELEASE_SCOPE.md) or [inspect the matrix](docs/release-scope/matrix.csv). The inventory covers 37 tests at 12 levels. **Zero of the 2,220 required D1 replicate rows have been adjudicated.** The matrix links related development evidence and records where each comparison falls short. D2 remains a separate experiment.

[CR1 intervention controls](docs/CAUSAL_WORLDS.md) illustrate this distinction. Knowing the intervention rule solves every case. The two hidden directions remain ambiguous with passive observations. Higher levels add pairs to track while graph depth stays fixed.

[TS2 delayed order](docs/TEMPORAL_STREAM.md) tests 12 lags. An exact history buffer using the known rule solved every case. Ignoring order still gave 74.82% accuracy, close to the 75% ceiling for an unordered pair. The sequence task supplies an extra input on every scored step, so these results describe prediction with an external signal.

[AS1 next-symbol forecasting](docs/AUTONOMOUS_SEQUENCE.md) supplies only symbols. The control that eliminates inconsistent rules scored 15,144 of 15,360 response forecasts under a fixed rule and 3,798 with fresh random responses. The block length, alignment and possible rules are known. The report separates response accuracy from easier predictions inside permutations.

[AV2 paired agreement](docs/AGREEMENT.md) crosses 24 speech clips with 24 digit images. The image classifier got all digits right, so agreement accuracy equaled speech accuracy. The 576 pairs reuse the same 48 items. [AV3](docs/INTERACTION.md) masks three quarters of each input. Across 20 masks on these same items, comparing two separate classifications scored 66.68% versus 62.53% for joint prediction.

[HR1 horizon controls](docs/HORIZON_STREAM.md) separate elapsed time from the number of competing writes. A 128-entry store retains an idle target across all tested delays, yet loses every target when 100 intervening writes introduce 200 new addresses. The report separates actual address hits from correct guesses. [HR2](docs/HORIZON_RANDOM.md) randomizes read order at fixed occupancy. Its clock control goes from 100% on ordered probes to 24.02–26.22% on randomized probes.

[Run the continual learning adapter](docs/PARTICIPANT_CONTINUAL.md) to report successful decisions, answer coverage and correctness among answers separately. The starter answered 12.8% of delayed edited queries with 1,000 tasks under informative support. It answered all of those correctly.

[CL1 continual correction](docs/CONTINUAL_EDIT.md) measures whether an edit reaches a new combination. [CL2](docs/CONTINUAL_INDUCTION.md) tests when a demonstration distinguishes four candidate rules. Both record delayed direct recall and collateral effects. These are synthetic controls with known task families and explicit memory.

After installing this branch, run these commands from its checkout. Choose a new directory for the export.

```sh
python -I -B -m bioneuron_bench.release_scope show
python -I -B -m bioneuron_bench.release_scope export scope-report
python -I -B -m bioneuron_bench.release_scope verify docs/release-scope --checkout .
```

The first two commands use the installed inventory. The third also checks the source tree and evidence files against the inventory.

### Review several reports together

Use the optional [participant scope report](docs/PARTICIPANT_SCOPE.md) to see which tracks you submitted, which you declined and which are absent. It lists benchmark requirements separately, including every replicate that still needs independent review. For an older submission, [check the original evaluator and plan](docs/PARTICIPANT_RECOVERY.md) before replay.

The [participant evidence index](docs/PARTICIPANT_SUMMARY.md) checks complete report folders and keeps each test’s denominator visible. It does not produce a combined score. To try it with the built-in controls, place your two-panel demo in `bundle/cx4` and streaming demo in `bundle/cx5`. Use the same installed revision for both.

```sh
python -I -B -m bioneuron_bench.participant summary pin bundle plan.json --model reference-suite --version CX7-v1
python -I -B -m bioneuron_bench.participant summary build bundle plan.json overview
python -I -B -m bioneuron_bench.participant summary verify bundle plan.json overview
```

Open `overview/index.html` for the comparison. CX7 lists missing CX2, CX4, CX5 and CX6 tracks. It omits the CX8 row when no continual report was submitted. Use the [scope report](docs/PARTICIPANT_SCOPE.md) to show all five statuses. The guide covers source binding for custom models and the extra inputs needed for paired reports.

### Compare independent speech and image inputs

The [paired-input guide](docs/PARTICIPANT_PAIRS.md) explains how to check your own local inputs or the approved AV2 development split. Once you have prepared a local folder with a `manifest.json` and permitted data, run the following commands from the installed development environment.

```sh
python -I -B -m bioneuron_bench.participant pairs demo paired-demo --local local-inputs
python -I -B -m bioneuron_bench.participant pairs verify paired-demo --local local-inputs
```

Verification checks input identity and report consistency without loading a participant model. It cannot authenticate model decisions or timing from the aggregate reports. Inspect any custom script before running it with local files.

### Check streaming predictions

Use the [streaming starter](docs/PARTICIPANT_STREAMS.md) to try TS2 and AS1 in a fresh directory after installation. The HTML and Markdown reports separate the response positions from the intervening permutation symbols. Verification replays the data without importing the submitted model.

```sh
python -I -B -m bioneuron_bench.participant streams demo stream-demo
python -I -B -m bioneuron_bench.participant streams verify stream-demo
```

### Try the two-panel demo

Run the [participant workflow](docs/PARTICIPANT.md) from the installed development wheel in a fresh working directory.

```sh
python -I -B -m bioneuron_bench.participant demo demo
python -I -B -m bioneuron_bench.participant verify demo
```

Open `demo/index.html` for the separate causal and memory summaries. The same directory contains Markdown, per-world CSV and the full JSON ledger. Verification reconstructs the results without executing an adapter. Reported state sizes are declarations. The demo cannot establish authorship or eligibility for ranking.

### Run a trusted custom learner from the installed package

Use a fresh virtual environment for this branch. After installation, move to an empty directory outside the checkout.

```sh
python -I -B -m bioneuron_bench.nec_custom init learner.py
```

Read the exported script before executing it. Edit its learner and memory declaration together. Only run code you trust locally.

```sh
python -I -B learner.py --out run
python -I -B -m bioneuron_bench.nec_custom verify run --source learner.py
```

Open `run/index.html` for the five stages. Preserve the script and the entire run directory, including the compressed trace. Verification reads the source as bytes and checks consistency. It cannot authenticate execution or certify memory isolation. The development diagnostic awards no official points.

[Custom adapter guide](docs/NEC_CUSTOM.md) · [Compare two edited runs](docs/NEC_REPEAT.md) · [Starter report](docs/nec-custom-example/report.md) · [Repository-only scalar replay of the unchanged starter](audit/nec_custom.py)

## Published v1.0.0-rc.1 · no official leaderboard

The following instructions cover the [tagged candidate](https://github.com/mhrsdev/BioNeuron-Bench/tree/v1.0.0-rc.1). Use its own checkout and a separate environment to reproduce the [release notes](RELEASE_NOTES.md). Running `pip install .` in the development checkout installs the development build instead.

Test how a learning system responds when feedback arrives late, stored values change and the rules shift during a stream. Start with a public synthetic exercise, compare against the built-in controls and replay the evidence. The scoring tool is a separate conformance check. This candidate cannot award official points.

[Downloads and checksums](docs/RC_VALIDATION.md) · [Install](INSTALLATION.md) · [Quickstart](QUICKSTART.md) · [Connect a model](MODEL_ADAPTER.md) · [Scoring](SCORING.md) · [Acceptance](ACCEPTANCE.md) · [Changes](CHANGELOG.md)

## One-line model run

After [installation](INSTALLATION.md), this command creates a 120-row composition panel and prints two control summaries.

```sh
python -B -c "from bioneuron_bench.extreme import run; r=run(tracks=('composition',),out='local-tiny'); print(len(r['rows']),r['summary'])"
```

## Install and check the candidate score

Use Python 3.12 in a clean environment and run reviewed code only. From the root of the tagged candidate checkout, install and check the scoring fixture.

```sh
python -m pip install .
python -m pip check
python -B -m bioneuron_bench.bns13_report fixture local-sample
python -B -m bioneuron_bench.bns13_report verify local-sample --precommit local-sample/precommit.json --review local-sample/review.json
```

Open `local-sample/index.html`. The tool recomputes a **synthetic** report. The generated review only demonstrates the file format. For a real sequence of model calls, use the [small adapter example](MODEL_ADAPTER.md) or run the full public Extreme core.

```sh
python -B -m bioneuron_bench.extreme --feedback partial --out local-core
python -B -m audit.extreme_replay core local-core partial
```

Use a fresh destination each time. Two built-in controls each process 1,251,900 events. Open `local-core/index.html` for phase scores and learning curves. [Read the reference results](docs/EXTREME_RESULTS.md) for expected behavior and limits.

## What actually runs

| Suite | Public coverage | Interpretation |
|---|---|---|
| [Historical alpha](QUICKSTART.md) | 24 axes × 7 levels × 5 seeds plus 70 width cases, 910 scheduled per default model | 805 tested by a standard reference, 105 mechanism cells unsupported. Only 19 predictive axes enter the partial index. |
| [X1a core](docs/EXTREME.md) | 4 tracks × 12 levels × 5 paired worlds × 2 controls, 480 cells per feedback treatment | Compare partial, full and absent teaching separately. Three treatments reuse the same worlds. |
| [CS1](docs/COMPOSITION_SPATIAL.md) | 4 axes, 7 levels, 48 axis–level–condition groups × 20 indices, 960 instances | Shortcuts under changed composition and geometry. Some retrospective upper bounds use labels. |
| [TS1](docs/CAUSAL_STREAMS.md) | 3 tasks × 7 levels × 20 indices, 420 cells, 40,320 decisions | Ordered events, next-step prediction and asynchronous inputs. |
| [AX1](docs/ADDRESS_COMPOSITION.md) | 2 variants × 3 address sizes × 20 indices, 120 worlds with 1,024 scored programs each | Addressed overwrite, new operand groups and program transfer. Six controls share the programs. |
| [BNS13-D1](docs/BNS13_GUIDE.md) | 37 endpoints × 12 levels × 5 replicates, 2,220 required evidence rows | Arithmetic and schema example only. No model has earned a score by generating the fixture. |
| [RC admission](docs/ADMISSION.md) | 20 to 10,000 independent worlds per registered level, with separate witness | Checks completeness and paired estimates. Repeated development runs cannot satisfy independent adjudication. |

Do not add these row counts into a single benchmark total. The evidence units, prior knowledge, feedback and independence requirements differ.

## Choose an evaluation

| Question | Run or read | What the evidence means |
|---|---|---|
| Can a model retain addressed values and act after a switch? | [Extreme X1a](docs/EXTREME.md) and [controls](docs/EXTREME_FIXTURES.md) | Four development tracks, 12 levels, five paired worlds, three feedback treatments |
| Can a rule recombine under new input structure? | [Addressed composition](docs/ADDRESS_COMPOSITION.md) and [spatial controls](docs/COMPOSITION_SPATIAL.md) | Probe memorization and shortcut dependence separately |
| Does timing carry information? | [Causal streams](docs/CAUSAL_STREAMS.md) and [alignment](docs/AV1.md) | Controlled temporal and multisensory evidence |
| Does extra computation pay for itself? | [Extra observations](docs/COMPUTE_BUDGET.md) and [fixed input](docs/COMPUTE_FIXED_INPUT.md) | Distinguish gathering data from spending more work on one observation |
| Can an evidence bundle support a candidate calculation? | [BNS13-D1 guide](docs/BNS13_GUIDE.md) and [weights](docs/BNS13_PROTOCOL.md) | 13 categories, 37 endpoints, 2,220 required rows. Missing evidence blocks the aggregate |
| How do earlier results reproduce? | [Alpha quickstart](QUICKSTART.md) and [knowledge task](docs/KAR.md) | Historical development protocols retain their own metrics |

The tagged candidate package version is `1.0.0rc1`. X1a, BNS13-D1 and the legacy alpha wire identifiers label different protocols. Keep the commit, protocol, adapter, timing and resource declarations alongside any results. A four-track run cannot populate a 13-category report. Synthetic controls can encode operation semantics or use auxiliary storage. Disclose these advantages when comparing models.

## Evidence and participation

The public Python runner executes in process. Only use trusted implementations. Keep unreleased examples, future inputs, private identifiers and secrets out of public reports. The [gate ledger](docs/EXTREME_GATES.md) separates repeatable arithmetic from work that requires independent review, including physical validity, cost instrumentation, secure execution and hidden evaluation. No public seed is a confidential test.

For a change proposal include a minimal reproducer, expected baseline, test or counterexample, and any licensing restrictions. Read the [contribution guide](CONTRIBUTING.md), [rules](RULES.md), [security policy](SECURITY.md) and [known limitations](LIMITATIONS.md). Historical releases [v0.2.0-alpha.1](https://github.com/mhrsdev/BioNeuron-Bench/releases/tag/v0.2.0-alpha.1) and [v0.1.0-alpha.1](https://github.com/mhrsdev/BioNeuron-Bench/releases/tag/v0.1.0-alpha.1) remain distinct.

Code and original documentation use [Apache License 2.0](LICENSE). Third-party resources retain their own terms.

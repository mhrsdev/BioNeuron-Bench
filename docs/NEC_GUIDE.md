# Running the NEC-D1 experiment

Read the [frozen design and provisional points](NEC.md) and [observed limitations](NEC_RESULTS.md) first. This is a trusted CPU experiment with synthetic inputs. It makes no physiological, general-intelligence, official leaderboard or cross-hardware efficiency claim.

## Commands

Use a source checkout with the project's Python environment and one numerical thread. Use fresh output paths and an external 240-second watchdog per experiment.

```sh
python -m unittest discover -s tests -p "test_nec.py"
python -m bioneuron_bench.nec --out my-nec
python -m bioneuron_bench.nec --standard --out my-nec-standard
```

The second command runs A–D on 20 worlds with reject-all and constant-zero controls. The third is optional for an otherwise identical model without a modulation interface. It evaluates A and B only, marking modulation and interaction unavailable. Do not impute those contrasts as zero. No network or third-party model loading is required.

## Files and clocks

* `summary.json` has component means, stages, paired intervals, control summaries, file digests and hardware metadata. Each candidate is first computed within one uninterrupted condition and world. Stage-local candidates use only the stage. Overall candidates are never derived from stage-local scores. See [example](nec-example/summary.json).
* `worlds.json` has world and stage statistics, reason and task counts, plus risk curves. An empty answered denominator yields null selective accuracy, answered Brier or risk. Coverage means fraction of solvable questions answered. Overall coverage and selective accuracy include attempted responses to impossible cases. Brier uses predicted probability of a correct substantive response on all test events, including rejected cases with confidence zero. This rewards calibrated rejections in that statistic but cannot bypass the separate task-accuracy gate. See [example](nec-example/worlds.json).
* `trace.csv` records observations by event type, feedback, costs, probes and internal events. This is judge evidence with retrospective fields including target and reason. Never pass it to models as an observation stream.

World IDs run from 0 through 19, stages from 1 through 5. Tick is zero-based within a world and arm. Live index counts observations through the current row, excluding internal rest and fault events. It is shared across arms for corresponding observations. Match task events by world and live index after excluding both rest and fault. Use tick for physical plots, keeping each trajectory separate. The trace uses empty cells for unavailable or inapplicable quantities. Cumulative and rolling accuracy count solvable tests, with the last 32 for rolling values. Retention is refreshed after each complete 32-item anchor panel. Weight change is the L1 change on the current event. Armed modulation is recorded even if no feedback arrives. Only feedback can use its gain. The resource limit applies to logical request units. It is independent of clock rate.

### Decoding the development profile

| Observation family | What it tests | Important prior |
|---|---|---|
| Online, acquisition, short memory | Read before write, supervised write, immediate query and later recall within the block | Visible address |
| Foundation, knowledge, long memory, anchor | Early facts at random later addresses and exact probes | Indexed storage, no retrieval search |
| Load and continual | Recurring addresses with increasing active set and new values from stage 3 | New labels overwrite prior associations |
| Rule and transfer | Binary relation with a hidden polarity and reversal. A swapped-operand query follows a supervised example | XOR is built in and commutative |
| Logic, generalization, composition | Parity of bits, parity on larger integers and combined reads of multiple early addresses | Shared arithmetic grammar |
| Temporal and sequence | Three previous bits inform order and predict a future event. Its value enters the stream after prediction | Known lag and recurrence |
| Spatial and multisensory | Modular diagonal direction and a pulse remembered across a separate task before a second modality arrives | Symbolic events, no raw sensor evidence |
| Noise, fault, budget | Majority vote, loss of eight anchor weights and finite limits | Faults spare the secondary trace |
| Constraints | Determine whether exactly one binary value satisfies bounds and partial observations | Constraint syntax and a missing-observation token are supplied |

## Adapter and integrity boundaries

The [reference adapter](../bioneuron_bench/nec_adapter.py) receives `observe(op, args, budget)` with immutable scalar arguments only. It returns a prediction (0, 1, or None), confidence in [0,1], logical cost and a descriptive action. An optional `update(op, args, label, dose)` follows prediction and scoring on feedback events only. Only `internal(kind, args)` handles the declared rest ticks and controlled faults. An action requesting information is logged and never supplies an extra label. There is no user-controlled reset. See the [runner](../bioneuron_bench/nec.py), [schedule](../bioneuron_bench/nec_world.py) and [scorer](../bioneuron_bench/nec_metrics.py).

The Python factory hook in `evaluate` is for trusted, compatible in-process fixtures only. It expects the same counter, weight and trace instrumentation and storage checks. It is not a general architecture isolation boundary. The driver checks the schedule against regeneration, buffer identity, observation count, finite state, completed anchor count, resource limits and unsupported intervention modes. These checks catch accidental discontinuity. They cannot exclude malicious in-place state changes. Do not load untrusted submissions here.

Costs count predefined primitive bundles, including logical reads, decisions and state changes. They exclude dispatch, logging and arithmetic performed by the judge. Feedback costs eight units and each rest tick costs 64. Clock time around observation, scoring bookkeeping, learning and internal actions is recorded separately. It excludes full validation, serialization, rendering and most judge overhead. Process RSS is sampled every 64 physical events and includes Python and accumulated reporting state. Numeric payload is two 256-element float64 arrays (4,096 bytes) plus unpriced interpreter and scalar state. The logical budget is a reference accounting instrument, not a hardware meter.

The [sample manifest](nec-example/manifest.json) identifies the original summary, worlds and locally generated trace. The raw trace is omitted from this source example. Recreate it with the command above. Compare schedules, discrete decisions, costs and arithmetic for replay. Clock and RSS observations will change, so exact fresh output hashes are not expected.

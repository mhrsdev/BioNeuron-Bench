# MA1 results · What Alpha memory measures

One bit carried from a correctly decoded cue to recall sufficed for every scored query. Erasing it by the first delay reduced balanced accuracy to 50% despite perfect cue decoding. This identifies a real state dependency. It supplies no evidence of a need for a large store, difficult retrieval or continual learning.

The [plan](MEMORY_AUDIT.md) preceded the [source lock](https://github.com/mhrsdev/BioNeuron-Bench/commit/74658a3ac7e22e6b9ded121b48b4fbf79e7a28b1). The [ledger](memory-alpha.json) covers 525 cells, 610,400 predictions including support and distractors, 16,800 scored recalls and 7.38 seconds including instrumentation. Each entry is mean balanced accuracy (%) over seven levels and five public seed indices with 16 recalls of each class per cell.

| Control | Short | Long | Retention |
|---|---:|---:|---:|
| Cue hold | 100 | 100 | 100 |
| Erase | 50 | 50 | 50 |
| Overwrite | 50 | 49.55 | 48.57 |
| Amplitude, no event marker | 100 | 100 | 48.57 |
| No reflection correction | 85.71 | 85.71 | 85.71 |

The cue hold advantage over erase was 50 points at every seed and level. No reflection correction still preserved every cue prediction but scored zero on level seven and 100% elsewhere. Amplitude alone discarded short and long delays because their feature values are bounded in magnitude by 0.18. Informative retention distractors broke that heuristic.

## Published baseline check

The [paired archive](paired.csv) yields these means without retraining. Every nonrandom family was exactly at 50% in all 35 cells per short or long axis. This follows for a deterministic stateless readout on identical balanced query inputs with no intervening updates. Retention supplies distractor labels, allowing some models to change between queries.

| Family | Short | Long | Retention |
|---|---:|---:|---:|
| adaptive | 50 | 50 | 51.43 |
| biophysical | 50 | 50 | 50.80 |
| lif | 50 | 50 | 51.07 |
| local_snn | 50 | 50 | 50.00 |
| mlp | 50 | 50 | 50.09 |
| random | 51.70 | 50.89 | 50.27 |
| statistical | 50 | 50 | 50.45 |

## State and eligibility

[The generator](../bioneuron_bench/tasks.py) encodes cue, distractor and recall directly in zero-based channel 10 as −0.5, −1 and +1. Short gaps contain 1–7 delays, long gaps 16–112, retention gaps 8–56. A query has no other nonzero coordinate. [The engine](../bioneuron_bench/engine.py) calls predict on **every** input before learn. Only examples and retention distractors release labels here. No adapter gets a phase argument. A cue can therefore be read before scoring. No correct answer is supplied on a recall.

The full control uses one logical payload bit plus an integer polarity vote accumulated on feedback, a mode identifier, fixed rules and Python object overhead. A logical bit is no claim of one physical bit. The rule uses known sign and reflection conventions. It is an explanatory ceiling.

[Participation rules](../RULES.md) require disclosure and prohibit answer caching across examples or runs. A disclosed online state holding an observed feature within an authorized episode, an external dictionary and a table caching final answers are materially different. The API permits state changes but cannot adjudicate them. A judge must specify whether the cue and recall constitute the same example and what representation may persist. A cache spanning independent examples is prohibited. Declaring an auxiliary store does not establish eligibility in a pure spiking track.

## MA2 · Separating capacity and lag

The [plan](MA2.md), [implementation](../audit/memory_addresses.py) and [ledger](memory-addresses.json) describe a separate construction check on noiseless artificial observations. It reuses MA1's cue-hold method directly, bypassing the Alpha SDK schedule. No teaching is supplied. The polarity is fixed positive. Every episode has a fresh reset, a random order of writes, a uniformly random requested address and one read. Both read delays and overwrite conditions use identical final bits. There are 2,560 independent draws per address count, repeated under the four matched conditions. The run took 2.20 seconds.

| Method | 1 slot | 8 slots |
|---|---:|---:|
| Last cue, either delay and overwrite condition | 100% | 56.48% |
| Addressed last write | 100% | 100% |
| Addressed first write without overwrite | 100% | 100% |
| Addressed first write with overwrite | 0% | 0% |
| Erased | 50.74% | 48.91% |

The last cue answers correctly when queried directly. Otherwise its value matches the independent target with probability one half. For eight slots this predicts 1/8 + 7/16 = 56.25%, close to 1,446 of 2,560. Copying identical matched outputs into a larger sample would exaggerate precision. Only the delay after the last write is fixed. The age of earlier items also includes intervening writes.

## Replay

From the development checkout with dependencies installed, use fresh output names. MA1 verifies the Alpha byte pins before starting. Differences in elapsed time are expected.

```sh
python -m audit.memory_alpha fresh-ma1.json
python -m audit.memory_addresses fresh-ma2.json
python -m unittest discover -s tests -p test_alpha_memory.py
```

These diagnostics do not credit a participant. See the [acceptance ledger](EXTREME_GATES.md) for additional controls.

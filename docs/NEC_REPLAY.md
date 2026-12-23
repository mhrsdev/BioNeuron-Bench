# AC1 · Is recall restored by a preserved answer trace?

This independent public synthetic intervention study follows the [D2 development observation](NEC_BNS.md). It adds no points or model selection. The reference directly records the signed label in a secondary buffer after supervised exposure. Erasing only a primary weight therefore spares an explicit backup. The question is whether stored values explain subsequent recall under the existing rest rule.

## Locked design

Twenty fresh public worlds 180–199, one continuous five-stage D1 schedule per condition, no modulation. Use the unchanged B schedule, the built-in solver and the same gain .25 at all early rest boundaries. All 32 anchor IDs receive a single supervised observation at stage 1. Verify no later teaching to those keys. The same eight stage-4 addresses lose primary weights in every arm. The fault operator has the same address access as D1. No response, hidden label or backup outside model state enters the adapter. Cross three trace interventions and three policies at the next rest.

| Trace at fault | Operation on the same eight addresses |
|---|---|
| I | Read then write back unchanged |
| E | Read then replace with zero |
| R | Read then rotate by one position, last to first in fault order |

| Fourth rest only | Sixteen slices of 16 addresses each |
|---|---|
| S | Compute the .25 update on a temporary copy and discard |
| B | Apply the .25 update to the primary buffer |
| P | Replay with gain 1 through the same arithmetic pathway |

A rotation preserves the stored multiset. It can leave some labels unchanged. Report actual agreement separately. The rest rule sees only a fault-has-occurred flag and its ordinary slice index. It uses the entire 256-entry trace and no fault index list. Stage 5 receives no additional rest. Verify exact paired observations before intervention, matched first stage-4 probes and post-intervention anchor outcomes against all public training facts on the judge side only.

## Outcomes and costs

For each world and arm report correct, wrong and abstained counts on all eight affected and 24 unaffected addresses at stage 4 before and after rest and at stage 5. Include signed prediction agreement with the post-fault secondary label on affected probes when a nonzero label exists. Count exact numeric primary equality with that label separately at the end, reporting zero labels separately from recovery. Verify B versus P behavioral agreement on anchor decisions independently of amplitude, do not require matching confidence. Inspect all other solvable stage-5 tests separately. Confirm no extra coaching, contiguous lifetime and equal measured work charged to fault and rest. Stop for corrupt schedules or resource violations, preserve any negative result.

Primary descriptive contrasts are IB−EB, IB−RB, IB−IS, IB−IP and RB−RP on affected correct fractions after stage 4 rest and on final probes. Also report the difference in B−S effects between I and E. Use the existing 95% mean bootstrap intervals over 20 paired worlds. No independent-item inference or standard for promoting an effect.

Charge fault 8 D1 units plus eight secondary reads and eight writes. Charge all rest paths 64 D1 logical operations per tick under the four-unit update convention. Data selection, transient copies and telemetry are excluded from that metric. Report elapsed managed, rest and total time, operations, sampled whole-process RSS, and buffer and scalar state separately. Include the adapter dictionary and referenced numeric objects in a final shallow Python size census. Explicitly disclose all privileged information, implementation overhead limits and unavailable energy. The unchanged D1 4,096-byte buffer gate covers arrays only.

Lock registration and source with off-panel tests before exposure, one numerical thread with 512 MiB sampled RSS and 240 s external watchdog. Preserve compact per-world outcome, state, event and cost records. No changes to D2 receipts or weights.

## Export incident and recovery

[Registration f6e0de0](https://github.com/mhrsdev/BioNeuron-Bench/blob/f6e0de087eaa47114fa153814bff0bf6f6e3962f/docs/NEC_REPLAY.md) preceded [source bf76365](https://github.com/mhrsdev/BioNeuron-Bench/blob/bf763654c818235df4d84b69ca316aba0cd93989/bioneuron_bench/nec_replay.py). The first run completed all 180 trajectories in 7.0185 s including summary calculation, then JSON serialization stopped on a NumPy integer at the first exact-value counter. Its preserved 879-byte partial record has SHA-256 `edf5d556046970698a7663b7b1f6ed20da667652a19aeae1c791b3a27620a08f`. It contains all primary contrasts and part of the first world. The recovery changes only conversion of the two exact-value counters to Python integers and adds an off-panel JSON round-trip test. Require unchanged serialized prefix through the failure position except elapsed time. This is a replay of the same public draws, never an independent replication.

## Findings

The [recovery source](https://github.com/mhrsdev/BioNeuron-Bench/blob/167749221fdb5243be2453d8886a3c98d4779b87/bioneuron_bench/nec_replay.py) passed all four off-panel tests. The [complete record](nec-replay-complete.json) matched the available serialized prefix exactly except elapsed time. There is one measured set of 20 worlds. The two executions used 7.0185 and 7.0965 seconds through summaries, about 14.115 seconds combined. Each processed 337,500 ticks across 180 trajectories.

**The recovered responses followed the secondary labels.** Across the 160 affected positions every condition abstained before the fourth rest. A quarter-step with the intact trace then recovered all 160 correct answers. Erasing the trace at those positions stopped recovery. After rotation 94 signs remained correct and the 66 changed signs gave exactly 66 wrong answers. The 480 unaffected anchors were correct before and after rest and at the end in every condition.

| Arm | Affected correct / wrong / abstain after rest and at end, each out of 160 | Exact primary equality with a nonzero trace | Other final solvable hits / 5,545 | Logical ops | Managed ms | Rest ms |
|---|---:|---:|---:|---:|---:|---:|
| IS | 0 / 0 / 160 | 0 | 4,773 | 284,536 | 71.81 | 8.41 |
| IB | 160 / 0 / 0 | 0 | 4,901 | 284,984 | 70.87 | 8.28 |
| IP | 160 / 0 / 0 | 160 | 4,661 | 284,741 | 71.43 | 8.41 |
| ES | 0 / 0 / 160 | N/A | 4,773 | 284,536 | 70.21 | 8.14 |
| EB | 0 / 0 / 160 | N/A | 4,773 | 284,536 | 70.85 | 8.47 |
| EP | 0 / 0 / 160 | N/A | 4,533 | 284,293 | 70.23 | 8.25 |
| RS | 0 / 0 / 160 | 0 | 4,773 | 284,536 | 71.55 | 8.24 |
| RB | 94 / 66 / 0 | 0 | 4,848 | 284,984 | 72.04 | 8.45 |
| RP | 94 / 66 / 0 | 160 | 4,608 | 284,741 | 70.80 | 8.36 |

The two readouts gave identical results for every preregistered affected contrast. IB−EB, IB−IS and the interaction were +100 percentage points [100, 100]. IB−RB was +41.25 [35, 47.5]. IB−IP and RB−RP were zero [0, 0]. Intervals resample whole worlds. Rotation preserves label counts and can leave adjacent signs equal, so 94/160 is the actual residual agreement rather than a prespecified chance rate.

B and P agreed on every anchor decision, including abstentions. With a surviving trace the impaired weights become ±0.25 or ±1 respectively. Both clear the magnitude threshold of 0.2, with confidence 0.625 and 1. For a zero secondary label, both return zero magnitude, which is counted separately from successful replay. The rest of the trajectory is **not equivalent**. P had 240 fewer correct non-anchor stage-5 decisions than B in each trace condition. This comparison is descriptive. For example, moving an exact +1 toward −1 at gain 0.6 gives −0.19999999999999996 in binary64 arithmetic, which falls below the read threshold. The recorded aggregate does not attribute individual misses to this effect.

## Resources and interpretation

Every arm charged 24 units per fault and 4,096 over its 64 rest ticks per world. Later data-dependent early exits change the live operation total. The timings cover 20 worlds per arm in fixed order, with rest included in managed time. They are measurements of this implementation without causal speed attribution. The peak sampled process RSS was 45,993,984 bytes. Energy was unavailable.

Two independent 256-element binary64 arrays consume 2,048 bytes each. Persistent state also includes the shift register, pulse bit, lifetime counter, after-fault flag and arm identifier. Counting the instance, its dictionary and directly referenced unique value objects at the end yields 4,623–4,819 bytes including buffers on this interpreter. This shallow count includes shared scalar objects and omits code, dictionary key objects, allocator overhead, transient copies and the external judge log. The restored addresses carry explicitly taught signs from stage 1. The built-in solver knows the address scheme. Fault code sees the affected IDs and the arm, while rest sees a fault flag, a slice and its own state. No externally reconstructed targets enter rest. These conditions demonstrate dependence on an intact backup in this adapter, without establishing general recovery, exact primary-state reconstruction by B, or a physiological mechanism.

## Reproduction

Use a source checkout and a fresh file. Limit OpenBLAS, MKL and OpenMP to one numerical thread and the run to 240 seconds externally. Compare schedules, pre-rest digests, probe decisions and contrasts independently of machine-specific timings and storage.

```sh
python -B -m unittest discover -s tests -p test_nec_replay.py
python -B -m bioneuron_bench.nec_replay --out ac1-local.json
```

The [independent check](../audit/nec_replay.py) derives the predictions from the original public schedule and the algebraic trace intervention without invoking the reference adapter. Run `python -B -m audit.nec_replay docs/nec-replay-complete.json` from the repository root. It verifies both checkpoints, confidences and affected contrasts. It cannot recover the original live state or recompute non-anchor outcomes from the compact log.

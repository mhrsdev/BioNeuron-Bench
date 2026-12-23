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

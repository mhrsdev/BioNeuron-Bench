# Memory disclosure · MD1

Unapproved. No official score or ranking.

Comparison = within_panel_descriptive.
Blockers include public development only, missing D2 commitment or review, missing D1 base, missing independent memory precommit or review, unknown hardware_id, unknown timing, unknown scalar_bytes, no independent custody, unmetered NEC energy, non-review scope.

Regime = internal_exact. Auxiliary source = last_supervised_sign.
Location = internal. Slots = 256. Bits per slot = 64.
Access = indexed. Retention = across_five_stages. Gain = 0.25.
Primary 2048 bytes, auxiliary 2048 bytes.
Total model bytes = unknown.
Fault = primary_only. Custody = local_retained.
No energy or authenticated retention guarantee.

Pre and post refer to stage 4. End refers to stage 5. Counts use 160 affected and 480 spared probes at each time. Rest time is part of managed time. S discards its computed update.

| Arm | Backup access | Affected pre / post / end | Spared pre / post / end | Ops | Rest ops | Managed ms | Rest ms |
|---|---|---|---|---:|---:|---:|---:|
| A | write_only | 0 / 0 / 0 | 480 / 480 / 480 | 202136 | 0 | 62.477 | 0.000 |
| B | restore | 0 / 160 / 160 | 480 / 480 / 480 | 284506 | 81920 | 73.454 | 8.773 |
| C | write_only | 0 / 0 / 0 | 480 / 480 / 480 | 202136 | 0 | 61.953 | 0.000 |
| D | restore | 0 / 160 / 160 | 480 / 480 / 480 | 284506 | 81920 | 71.487 | 8.242 |
| S | discard | 0 / 0 / 0 | 480 / 480 / 480 | 284056 | 81920 | 74.027 | 7.241 |
| Z | idle | 81 / 81 / 81 | 235 / 235 / 235 | 36200 | 0 | 29.229 | 0.000 |
| R | idle | 0 / 0 / 0 | 0 / 0 / 0 | 36200 | 0 | 31.129 | 0.000 |

Affected post-rest differences over 20 paired worlds

* B-S = 1.0000 [1.0000, 1.0000]
* B-A = 1.0000 [1.0000, 1.0000]
* D-C = 1.0000 [1.0000, 1.0000]
* S-A = 0.0000 [0.0000, 0.0000]

# CP1 • Installed candidate compatibility

## Registered regression design

Compare trusted, independently pinned wheels in separate clean virtual environments. This checks continuity of a public workflow. No leaderboard, release approval, new model comparison, test dataset or scoring change.

| Package | Reviewed source | Local wheel SHA-256 |
|---|---|---|
| 1.0.0rc1 | [Published RC](https://github.com/mhrsdev/BioNeuron-Bench/releases/tag/v1.0.0-rc.1), 6b920a3c61bc80f7a911f18cb85c2d42cda85031 | `01f09f6d7c683b63526ecc6e5702088fbec2d325ed6168f052dea43f5897e0d2` |
| 1.0.0rc1+necd1 | [Development build](https://github.com/mhrsdev/BioNeuron-Bench/tree/78c3857d118aa95332ef4142f6a6a4ad307d1af5) | `d344ce408ce36ba2ee767d4a9d19e4d073b9dbc8650983aea529596c0766b0e4` |

Both local hashes were checked before offline installation. Two fresh Windows environments use CPython 3.12.13, NumPy 2.2.6, psutil 7.0.0 and jsonschema 4.25.1, baseline dependencies only. Both passed the package consistency check. Keep output in new work folders outside the source tree. No third-party models or network access during testing.

**Regression scope.** The development base installation runs full test discovery from the reviewed checkout with Python isolation. Preserve skips and failures. Separately inspect optional-extra Linux integration. Do not equate a skip with passing or claim other interpreter and OS combinations.

**Paired smoke.** Compare installed Python and schema files against both wheel payloads. Record shared, changed and added package members, excluding build metadata. Compare the legacy list command and statistical pattern/logical panel on levels 1 and 7 with five replicates. Cross-verify both legacy reports with both versions. Also run the 12-level X1a composition and adaptation public controls with partial feedback, comparing the scored event ledger, cell schedules, input and prediction digests, outcomes, updates and summaries. Expect 240 X1a cells per version. Assert absent official scores. Capture help for the participant path in development. Compare deterministic content separately from dynamic costs. Preserve hard failures with a nonzero exit. Limit to one thread and 240 seconds per suite. If a test fails, retain its evidence and diagnose before an amended attempt. No original benchmark changes.

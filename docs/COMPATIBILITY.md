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

## What matched

The [locked checker](https://github.com/mhrsdev/BioNeuron-Bench/blob/822db86b681738f2ee36b012d22a08b859b214fd/audit/compatibility.py) checked installed Python and JSON package files against their own wheels. All 61 shared files were byte-identical. The development build added 47. That excludes distribution metadata, dependencies, non-JSON resources and operating-system behavior.

Both legacy readers accepted both reports and recomputed 20 cells per report. The legacy panel presented 1,920 observations in each installation. Each X1a panel contained 240 cells, 23,040 scored events and 7,930 updates. Official scores remained unavailable. Deterministic outputs matched in all four checks below. The canonical projections exclude process costs and differ from a whole-report file hash.

| Matched data | SHA-256 in both environments |
|---|---|
| Legacy list | `f84c87b404ea2ae4ab0ef2eba6ac70fd2f59acd563472daab262a389337fadb8` |
| Legacy schedule, predictions and outcomes | `75be8d8fb9d2b277184f94a962258c4c3dfaa7aceedf57ad9ea0d8571c27b54f` |
| X1a control projections and summaries | `2108188c9ff79906feaf79a9a4de1f52b523b797a37b34189fdf8be7fc50d717` |
| X1a scored JSONL bytes | `61e78704ce7a843e2c1b5da8232eb183dcc8d770d92f66dbfaf9eb15f5425f2a` |

## Installed-suite amendment

The first isolated `python -I -B -m unittest discover -s tests -v` encountered a checkout-only import error in `test_alpha_memory`. The result was 294 passes, ten skips and one loader error among 305 entries. The source-only `audit` helpers were unavailable under isolation. A later test inserts the checkout into the module search path, potentially obscuring whether subsequent imports came from the reviewed wheel. Preserve this first failure. Before repeating discovery, explicitly load the installed package, bind the audit namespace to the reviewed checkout helpers, remove the checkout root inserted during discovery, and check all imported package paths at discovery and completion. Keep every test unchanged and run only the amended regression. Do not regenerate either panel. Run the four previously blocked checks first, once within the complete suite.

# CX2 · From an installed wheel to a custom NEC trajectory

Registration. This is a development workflow for **trusted single-file Python adapters** using the existing five-stage D2 track. No new score, private data, hidden environment, dynamic import by participant name or release. The [A0 bridge](NEC_A0.md) remains useful for vectors without compatible interventions. It skips faults and rest. This workflow instead reuses [D2](NEC_BNS.md), [MD1](NEC_DISCLOSURES.md) and their signed diagnostics directly.

## Frozen example and measurement

1. Use a fresh public wheel installation outside the source tree, Python isolated mode, a new local script and an empty output path. Initialize a human-readable adapter from package resources. Explicitly review and run the script. No model code runs during initialization or verification. Bind the exact local script bytes, installation source digest, configuration, compact evidence and trace hashes. Executing a user program is not a security boundary. Reject missing required capabilities without silently skipping a stage or inventing results.
2. Use an independent demonstration adapter with no base adapter inheritance or task solver. A read uses its visible address. Other operations share slot 255. Start two zero binary64 arrays of 256 slots. Predict from the primary sign, abstaining when magnitude is below .125. Confidence for a substantive answer is (1 + magnitude)/2. Learn only after the current prediction on scheduled feedback. Move the primary towards the signed label at gain .5 + .5 × dose. Move the auxiliary value towards it at gain .25. At rest move primary towards auxiliary at gain .5 in 16 contiguous slices or compute and discard for sham. A fault clears the specified primary slots alone. A secondary smoothed label trace still contains explicit supervision. Declare the address prior, fixed indexing, scalar overhead boundary and operation conventions. This deliberately simple example is neither a strong baseline nor an architecture-neutral evaluator.
3. Run the unmodified D2 panel once per installation. All 20 worlds, seven arms including sham, constant and reject controls, five continuous stages, original limits and existing bootstrap. No tuning. Report signed NEC, raw and balanced accuracy, retention, Brier, coverage, detection, costs and limits. Missing energy and hardware evidence remain unavailable. No D1 submission, combined candidate or official score.
4. Separately replay the retained event log and verify regenerated outputs. Require exact round-trip decisions within one run. Compare independent installation runs on schedule and live output digests, accounting for platform differences in timing and memory. Active CPU time capped by an external 240 s timeout per command, one numerical thread, no network during measurement. CI may repeat. Retain only compact artifacts publicly. Reject source mismatch, incomplete artifacts, contradictory disclosures, discontinuous state, corrupt or missing traces and modified reports. The local manifest is an integrity aid, not independent authentication.

## Intended console path

```sh
python -I -B -m bioneuron_bench.nec_custom init learner.py
# Inspect learner.py before executing it.
python -I -B learner.py --out run
python -I -B -m bioneuron_bench.nec_custom verify run --source learner.py
```

The verification command reads script bytes without executing them. The adapter receives immutable visible observations and local quotas, never judge events or scoring labels. Only an authorized update receives a revealed label. The arm-specific factory supplies sham behavior. The runner does not load third-party plugins, client checkpoints or URLs.

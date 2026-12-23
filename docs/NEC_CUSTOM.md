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

## Fresh installation and editing

Use the experimental source revision below in a new folder. It includes CX2, which the earlier tagged release predates. Example for a POSIX shell and CPython 3.12, starting **outside** any checkout, with access to package dependencies during installation only.

```sh
python3.12 -m venv cx-env
. cx-env/bin/activate
python -m pip install "bioneuron-bench @ https://github.com/mhrsdev/BioNeuron-Bench/archive/d8ab8f9d4e59355c79be2b3916de53950c866afe.zip"
mkdir cx-work
cd cx-work
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -B -m bioneuron_bench.nec_custom init learner.py
cat learner.py
# Inspect, edit if desired and save before executing. Only run code you trust.
python -I -B learner.py --out my-run
python -I -B -m bioneuron_bench.nec_custom verify my-run --source learner.py
```

On Windows, activate with `cx-env\Scripts\Activate.ps1`, use `Get-Content learner.py` to inspect the example and set each thread-count variable through `$env:`. For exact replay retain the original wheel, environment, source and complete output directory. Run in a local, non-symlink directory with a fresh output name. Avoid concurrent writes. A failed run may leave incomplete evidence. Preserve it and investigate before attempting a new run. The CLI does not import a file named on the command line. Isolation flags limit Python's search path but cannot sandbox a trusted script.

### Replace the learner

Edit the body of the exported class rather than adding a module path to benchmark configuration. Keep the explicit call to `adapter_cli(Learner, MEMORY, __file__)`. This interface targets the two-array D2 profile only.

| Callback | Contract |
|---|---|
| Constructor | Keyword `sham`, Boolean. New zeroed, independent writable binary64 vectors `weights` and `trace` of length 256 each. Keep array identities throughout the run. Class attribute `modulation = True`. Declare every scalar instance field including `lifetime` and `sham`. |
| `observe(op, args, budget)` | Increment lifetime once per live event. Return binary integer or None, confidence of correctness from zero to one (zero on abstention), nonnegative integer cost and a short action name. No label available. |
| `update(op, args, label, dose)` | Consume only a revealed label. Return additional integer cost and nonnegative absolute primary change. Live costs together must fit 64, 64, 48, 16 and 12 units across the five stages. |
| `internal(kind, args)` | On fault apply the declared damage. On rest compute the transition without feedback and discard its effect in sham. Return integer cost and absolute primary change. D2 requires 64 units per rest slice. |
| `buffers()` | Return 4,096 tracked numerical bytes. Python objects, scalars, increments and transient allocation are outside that count. Process RSS is sampled separately. |

Keep the memory declaration consistent with actual persistence, fault coverage, source and gain. Example costs charge four abstract units to observe, eight more per update, one per fault address and four per slot for rest. This accounting convention cannot establish physical work or energy. The adapter may infer workload from visible operation kinds and budgets. These are public tasks and the code is trusted. Disclosure checks cannot detect concealed state, outside access or dishonesty.

### Reading a run

Open `index.html` locally or read `report.md`. Inspect `stages.csv` for all 35 arm-stage means, `summary.json` for signed intervals, paired contrasts and unavailable fields, and `panel.json` for per-world records. A rejected solvable query counts as a miss. Calibration includes unsolvable tests. [D2](NEC_BNS.md) defines the complete arithmetic and arm mapping. Synthetic sensitivity examples in the report are hypothetical only.

Verification requires all eight artifacts including `trace.jsonl.gz`, `disclosure.json` and `manifest.json`. It checks the submitted file bytes, evaluator source digest, inventory and hashes, replays the recorded decisions against the public schedule with MD1, then regenerates the four report files. This is an internal consistency test. It does not rerun the submitted script or authenticate execution. A user able to replace all evidence could also replace the unsigned manifest. Independent acceptance would additionally require separately controlled provenance, held-out evaluation, complete D1 evidence, resource validation and a ratified scoring policy. See the [release gate](NEC_RELEASE_GATE.md).

## Observed installed example

One clean wheel from [the locked implementation](https://github.com/mhrsdev/BioNeuron-Bench/commit/d8ab8f9d4e59355c79be2b3916de53950c866afe) ran outside its checkout with CPython 3.12.13 and NumPy 2.2.6, Windows AMD64. The wheel SHA256 for this build was `f2e70e2d06fbec9f3143349e8dd0e11ac54180a42273cd586dd6ee0479b50bc0`. Rebuilt wheels may differ in archive metadata. The [manifest](nec-custom-example/manifest.json) records the source and implementation digests.

The run covered 140 trajectories and 257,380 ticks. Primary signed NEC was **0.24788** with 95% world-bootstrap interval [0.24084, 0.25506]. Mean raw accuracy fell from 77.72% at Foundation to 55.79% at Endurance Limit. In the final stage, the primary arm correctly abstained on only 33.89% of unanswerable probes. These public results illustrate how to inspect weaknesses in an adapter.

Rest with intact auxiliary supervision increased the signed diagnostic by 0.02711 [0.02406, 0.03042] against sham. In every world primary and sham retained 24 of 32 anchors at the end, versus 32 of 32 with rest. The fault erased only primary slots. After a single supervised update, the auxiliary magnitude is .25, enough for a .5 rest gain to restore .125, exactly the answer threshold. This is supervised memory reuse. Stage 4's last recall already includes the rest effect, so the stage 5 minus 4 contrast is zero. The modulation-only contrast of 0.00029 [−0.00117, 0.00201] includes zero.

The installed verifier passed on the retained original run. The local panel timer recorded 8.73 s including event handling and trace writing. Timings are descriptive and hardware-specific. The [reader report](nec-custom-example/report.md), [stage table](nec-custom-example/stages.csv), [summary](nec-custom-example/summary.json), [memory declaration](nec-custom-example/disclosure.json), [per-world records](nec-custom-example/panel.json) and [static HTML source](nec-custom-example/index.html) are compact examples. The 9,402,570-byte compressed trace is deliberately excluded. To verify a run, use your own freshly generated complete output directory. Do not combine runs or expect byte-identical timing records.

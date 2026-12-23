# Independent development checks

Scope at revision `6f3b622`. This is an implementation review of synthetic fixtures. No independent final judge operated. Seeds, tasks and controls are public.

## Reproduce

Use Python 3.12, NumPy 2.2.6 and psutil 7.0.0, one BLAS thread and a fresh checkout. Output must be new.

```sh
python -B -m unittest discover -s tests -v
python -I -B audit/smoke.py
python -B -m bioneuron_bench run --model statistical --axes pattern,logical --levels 1 --seeds 5 --out results
python -B -m bioneuron_bench verify results
python -I -B audit/verify.py results/report.json
```

The [independent calculator](verify.py) shares the public task generator. It reconstructs seed pairs, fingerprints, target and feedback order, confusion, balanced accuracy, chance adjustment, partial index and percentile interval. It accepts only successful applicable cells plus predefined unsupported mechanisms. Preserve failures separately. It does not rerun arbitrary submissions. For built-ins the [smoke test](smoke.py) checks every decision including training twice. The common generator and host can mask shared errors.

## Observation

Two level-one exercises, five paired public seeds, 48 scored observations per seed per exercise. Mean balanced accuracies follow. All 80 development cells replayed exactly, excluding timing.

| Control | Pattern | Logical |
|---|---:|---:|
| Random | .5083 | .4917 |
| Class centroid | 1.0000 | .6083 |
| LIF rates + centroid | 1.0000 | .6083 |
| Adaptive rates + centroid | 1.0000 | .6083 |
| MLP | 1.0000 | .5500 |
| Local spike output | 1.0000 | .3542 |
| Passive voltage + centroid | 1.0000 | .6083 |
| Additional adaptive spike output | 1.0000 | .6708 |

The extra control changes only the output threshold of the local classifier. Its offset decays by .85 and increases by .3 after a spike. Training uses identical inputs and weights. Of 240 scored logical decisions 76 changed, from 85 correct to 161. All five paired differences favored adaptation. Pattern stayed at 240/240. This exploratory diagnostic followed review of the centroid controls. Equal aggregate scores do not imply identical algorithms. The small public fixtures cannot establish generalization or biological fidelity.

## Trust limits

[Tests](../tests/test_audit_integrity.py) check mutated copies, wrong labels, invalid classes and seed, order, status and score edits. Read-only arrays are advisory. A model can make its local copy writable. That mutation did not alter the current feedback or future inputs. The API passes no future trials. In-process code can inspect shared Python state, so the process cannot protect hidden answers from malicious adapters. Neither a digest nor the independent calculator prevents wholesale replacement of a ledger. The judge needs externally committed hashes and witnessed replay.

[Boundary tests](../tests/test_audit_boundary.py) check CLI model selection in a child process, negative resource declarations and the [development container profile](../docker/README.md). Docker arguments were tested locally. Runtime isolation, accelerator accounting, adversarial execution and a separate host were not validated. No score depends on self-reported costs. The rules remain a draft.

# Find a participant command

Use this directory when `participant --help` lists only `init`, `demo` and `verify`. The nested routes are separate parsers. Keep the complete prefix, including `streams`, `pairs`, `continual` or `summary`, when reading the shorter usage text printed by Python.

From the trusted development checkout, list commands without importing a model or reading results. The first example needs only standard Python. The last example checks every listed help route in a clean temporary folder using the active interpreter.

```sh
python -I -B audit/participant_commands.py
python -I -B audit/participant_commands.py sequence
python -I -B audit/participant_commands.py --mode data
python -I -B audit/participant_commands.py --check
```

For `--check` use a virtual environment with the matching reviewed development wheel installed. Confirm the exact revision and package scope under [the reproduction checklist](REPRODUCIBILITY_CHECKLIST.md). Many development snapshots share the same version string. The [published RC](COMPATIBILITY.md) predates these routes. Help checks only exercise argument parsers. They do not attest package provenance, validate model behavior or award benchmark credit.

## Decide what may run

* **data** invokes installed verifier, indexing or inventory logic. Some commands write files, replay synthetic events or require authorized local data. A verifier's `--source` reads bytes for validation without executing the learner. A matching digest alone cannot authenticate a submission.
* **starter** writes a Python file for inspection. Executing that file later runs arbitrary code with your permissions. Review it and its imports first. Isolation flags do not sandbox it.
* **reference** runs bundled controls. A report passed to the dendritic panel is data. The command also computes the comparison panel.
* **mixed** covers Studio. Use existing report inputs for data-only rendering. The `--run-extreme` switch launches model evaluation. Install the studio extra for graphics.

## Pick a task

Every row below uses the prefix `python -I -B -m bioneuron_bench.` immediately followed by the listed suffix, then `--help`. The links include the exact input layouts, limitations and examples. Use different new folders for different experiments.

| Goal | Suffix | Routes | Guide |
|---|---|---|---|
| See coverage and unsupported endpoints | `release_scope` | show, export, verify | [Inventory](RELEASE_SCOPE.md) |
| Test interventions and address recall | `participant` | init, demo, verify | [CX4](PARTICIPANT.md) |
| Predict ordered and autonomous streams | `participant streams` | init, demo, verify | [CX5](PARTICIPANT_STREAMS.md) |
| Check paired speech and image channels | `participant pairs` | init, demo, verify | [CX6](PARTICIPANT_PAIRS.md) |
| Track learning, correction and abstention | `participant continual` | init, verify | [CX8](PARTICIPANT_CONTINUAL.md) |
| Bind a bundle and replay its index | `participant summary` | pin, build, verify | [CX7](PARTICIPANT_SUMMARY.md) |
| Test continuous five-stage endurance | `nec_custom` | init, verify | [CX2](NEC_CUSTOM.md) |
| Compare two endurance runs | `nec_repeat` | direct | [CX3](NEC_REPEAT.md) |
| Run built-in endurance controls | `nec` | direct | [NEC](NEC_GUIDE.md) |
| Compare synthetic dendritic responses | `dendritic` | init, panel | [DB1](DENDRITIC_CONTROLS.md) |
| Compare stable and switched tasks | `resource_switch` | init | [ER2](RESOURCE_SWITCH.md) |
| Render supported local reports | `studio` | direct | [Studio](STUDIO.md) |

The summary index accepts specific CX2, CX4, CX5, CX6 and CX8 layouts. An absent track carries no evidence. An unsupported track has an explicit decline. A participant abstention is a decision within an evaluated track. Preserve these distinctions and use each track's stated denominator. There is no combined score.

## Installed smoke check

The [fixed route checker](../audit/participant_commands.py) ran against the Windows [CP2](COMPATIBILITY_EXTRAS.md) all-extras installation. It passes each route as a fixed argument list ending with `--help`. Search text only filters that list. An initial checker defect split the digit from the `--av2` option. The parser returned success but the check stopped on the eleventh route. After extending the checker to recognize digits in option names, **25 of 25 routes** returned success with the expected help tokens. No learner or model evaluation ran. The two local console log hashes below document the incident. They are machine-dependent and are not replay requirements.

| Log | SHA-256 |
|---|---|
| Initial stop | `7fa2ca511abc04a74f5f9748ebd5e27453cd42e7a0a9605827409fa137822df6` |
| Corrected | `d0f36c3854cf11705cfcfdde57ee908a6f7555c469e922ad68018469c5095102` |

# POS2 • Recover a participant verification environment offline

## Prospective plan

[POS1](PARTICIPANT_SCOPE.md) made missing continual-learning coverage explicit. Its installed demonstration included CX8, while the omitted-CX8 case used a fixture. Check an actual [pre-CX8 custom index](PARTICIPANT_SUMMARY.md) using its unchanged evidence. In that original evaluator no continual module exists. Correct the POS1 helper to consult CX8-only fields only for CX8, including when another track is declined. Never modify either installed evaluator, a submitted bundle, a historical pin, SC1, previous exports or score rules.

[CP1](COMPATIBILITY.md) checked continuity of two prediction protocols. Here the risk is different. Several development builds have the same distribution version but different evaluator scopes. Require both a separately retained canonical CX7 plan digest and a trusted operator's independent raw wheel SHA-256. Compare the archived embedded SC1 digest with the plan and recompute the package source inventory directly from the wheel. Inspect bounded bytes only, never importing or extracting wheel code. Provide an optional exact installed-package check after recovery in an isolated environment. A positive preflight authorizes no release. It does not validate decisions, trust a signature, authenticate an operator or establish dependency equivalence.

### Reviewed material

| Build source | Independently retained wheel SHA-256 |
|---|---|
| [CX7](https://github.com/mhrsdev/BioNeuron-Bench/tree/66fcdcedb753ca53d7f95099837129bade6cb4fd) | `eb3787c36a03d5b69616f8dc8de066757d0cd20b1e734800f8822cc58199f182` |
| [CX8](https://github.com/mhrsdev/BioNeuron-Bench/tree/19520a190d821fe69ebee412c789903c0d1421fe) | `212e94110663e732dd1ecce5ed54f87d5071d23ec51dd3ccecd095fefcb5c8e3` |
| [CP2](COMPATIBILITY_EXTRAS.md) | `d344ce408ce36ba2ee767d4a9d19e4d073b9dbc8650983aea529596c0766b0e4` |

Check all six combinations of these wheels with the two published plan pins, without executing the candidate packages. Require acceptance only on matching scope. Preserve failures. With the original trusted CX7 wheel and a fresh virtual environment, install baseline dependencies offline from the approved cache. Check the installed payload and dependency consistency, then build and verify POS1 for the original CX7 custom index. Require rejection under the differently locked CP2 environment. Keep [CX8 verification](PARTICIPANT_SCOPE.md) as previous evidence without rerunning it. Exercise invalid pins, modified package members, wrong types, duplicate entries and an original-scope absence regression. Use one CPU thread and at most 240 seconds per command. No new prediction runs, no external datasets and no network installs.

## Observed compatibility

All three distributions report `1.0.0rc1+necd1`. Their SC1 inventories differ. These results concern the exact retained wheels above. They do not establish a blanket compatibility rule for a version name or a commit.

| Retained CX7-format plan | CX7 wheel | CX8 wheel | CP2 wheel |
|---|---|---|---|
| [Original custom NEC-only](PARTICIPANT_SUMMARY.md) | Match, 103 members | Rejected | Rejected |
| [Continual only](PARTICIPANT_CONTINUAL.md) | Rejected | Match, 106 members | Rejected |

The counts cover package Python and JSON files, including the scope lock. Every match here is a preflight result. The original CX7 wheel also passed the installed payload check after a fresh offline installation. The [coverage replay](PARTICIPANT_SCOPE.md) then recovered the original index digest `83cba384033a920d4aa6ba966ebcb1965ffcd3d2627292857224f77f72ad31d9`. Building and independently verifying the new coverage exports both produced `81548e784a550b06e0b661fcdcc6c9a85843460295126d4dbd4f5b4ac9a22386`. The CP2 environment rejected the same original plan.

**The actual original packet has one tested CX2 panel. CX4, CX5, CX6 and CX8 are absent.** The original index has no explicit CX8 entry. Absence establishes no capability claim. The original CX7 installation cannot evaluate a CX8 declaration.

This extends the initial POS1 installation instructions. A matching pre-CX8 evaluator can check a packet that predates continual support. The [corrected helper](../audit/participant_scope.py) consults continual-specific fields only for CX8. In particular, a declined CX5 setting in a matching old installation no longer requires a newer module. All four POS1 fixtures and four [recovery checks](../tests/test_participant_recovery.py) passed, including wrong scope, altered source, duplicate fields, incorrectly typed flags and availability boundaries.

## Recover a matching verifier

Keep your original model bundle, plan, summary directory, any required permitted paired inputs and **independently retained** plan digest together with a record of the evaluator build, trusted wheel digest and dependency inventory. Preserve the evidence unchanged. The manifest digest is over canonical content. The wheel digest is over the entire file. They are different types of pins. Never use a new pin taken from a mismatched candidate to force acceptance.

The following POSIX example assumes the reviewed [POS2 checkout](https://github.com/mhrsdev/BioNeuron-Bench/tree/7429d8e786db2af4c27ca1d78d5011dd06ac215a), an independent trusted CPython 3.12 interpreter `BASE`, a fresh virtual environment path `VENV`, a prepopulated trusted offline uv cache, and absolute paths. Set `PLAN`, `PIN`, `WHEEL`, `WHEEL_SHA`, `BUNDLE`, `INDEX` and `OUT` from the original inventory and choose a new external destination for `OUT`. Use the actual original installation sources. An arbitrary rebuild can have different wheel bytes.

```sh
set -eu
export UV_PYTHON_DOWNLOADS=never
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
"$BASE" -I -S -B audit/participant_recovery.py "$PLAN" --expect "$PIN" \
  --wheel "$WHEEL" --wheel-sha "$WHEEL_SHA"
uv venv --offline --python "$BASE" "$VENV"
PY="$VENV/bin/python"
uv pip install --offline --link-mode copy --only-binary :all: --python "$PY" \
  "$WHEEL" numpy==2.2.6 psutil==7.0.0 jsonschema==4.25.1
uv pip check --offline --python "$PY"
"$PY" -I -B audit/participant_recovery.py "$PLAN" --expect "$PIN" \
  --wheel "$WHEEL" --wheel-sha "$WHEEL_SHA" --installed
"$PY" -I -B audit/participant_scope.py build "$BUNDLE" "$PLAN" "$INDEX" "$OUT" --expect "$PIN"
"$PY" -I -B audit/participant_scope.py verify "$BUNDLE" "$PLAN" "$INDEX" "$OUT" --expect "$PIN"
```

On Windows use `Scripts/python.exe` inside the virtual environment. The recorded Windows check used CPython 3.12.13, attrs 26.1.0, jsonschema-specifications 2025.9.1, referencing 0.37.0, rpds-py 2026.9.1 and typing-extensions 4.16.0 alongside the direct pins above. For a CX6 track also supply the original authorized input route to both POS1 commands.

The [preflight](../audit/participant_recovery.py) uses the standard library. It checks the supplied digests before interpreting the package and accepts a restricted local wheel layout, bounded to 16 MiB compressed and 32 MiB declared contents. It checks SC1 sources with the registered line-ending rule and compares installed package files byte for byte with `--installed`. It does not verify compiled caches, dependency behavior, interpreter provenance, execution of the original learner or authenticity of the pin authority. Use new environments only. Run the independent plan check before installing any candidate. If the original trusted wheel or pin cannot be recovered, leave that evidence unverified. No software version guess, regenerated metadata or arithmetic adjustment substitutes for the missing chain.

# BI1 • Identify an installed development build before the first run

## Registered design

The three retained development wheels in [POS2](PARTICIPANT_RECOVERY.md) carry the same version label and different scope digests. The [SC1 inventory](RELEASE_SCOPE.md) validates evaluator sources, while POS2 starts from a retained plan and an exact wheel. A new participant may have neither. Provide a standalone checkout command to inspect an existing installation, compare it with the reviewed checkout and verify an externally retained build or scope digest before generating any results.

Use only standard Python and reviewed checkout audit helpers. Read installed package bytes and distribution metadata without importing benchmark code or running adapters. Require an isolated, non-editable virtual environment with one distribution, staged regular files, bounded sizes and no ambiguous package layout. Read the canonical embedded SC1 lock and reconstruct its normalized package mapping with the original CRLF-to-LF rule. Check installation record hashes and sizes for the Python package, schemas and required distribution metadata. Do not print local paths, install URLs or user identifiers.

Keep the original SC1 digest unchanged. Distinguish it from a separate BI1 build fingerprint over exact package byte hashes and distribution metadata hashes. Pin the latter by hashing canonical sorted compact ASCII JSON of a mapping with fields `format` (BI1), `version` (installed distribution version), `package` (relative Python and schema paths including the lock) and `metadata` (METADATA, WHEEL and entry_points.txt). Avoid installer-specific RECORD bytes, launchers, bytecode, absolute paths, cache state and direct URL records. A rebuild can change the fingerprint while retaining the same SC1 scope. The wheel archive digest stays a third distinct pin. No identity attestation, submission admission or official score.

### Planned exercises

Use the retained reviewed CX7, CX8 and CP2 installations, followed by a fresh offline build and installation of the README development path with studio support. Check stable repeat display and exact expected-pin verification, require wrong-pin rejection and reject the earlier scopes against the current checkout. Include corrupted record, source/metadata drift, missing files, noncanonical lock and ambiguity fixtures. Run [installed route discovery](PARTICIPANT_COMMANDS.md) on the fresh environment without model or data access. Keep all previous wheels, installation trees, public locks and release policies untouched. Each test command has one thread and a 240-second bound.

## Participant instructions

Use a fresh, non-editable development installation in a virtual environment as described in the [README](../README.md). From the reviewed checkout, check the installation before gathering results. The [inspector](../audit/build_identity.py) and its [file-reading helper](../audit/participant_recovery.py) belong to the checkout, so the wheel alone is insufficient for these commands.

```sh
python -I -B audit/build_identity.py --checkout .
python -I -B audit/participant_commands.py --check
```

The first command prints one JSON object. Preserve it with the source revision, exact wheel hash, dependency versions, operating system and run records in your own evidence directory. Use only the pins of a trusted installation. For a subsequent check, replace the variables below with those independently retained values.

```sh
python -I -B audit/build_identity.py --checkout . \
  --expect "$BUILD_SHA256" --expect-scope "$SCOPE_SHA256"
```

* `inspected` means the local inventory passed internal checks without an external comparison.
* `matched` means every **requested** check passed. Inspect the three `checks` flags. Using only `--checkout` checks the normalized evaluator inventory and embedded lock, without requiring the same package metadata.
* `rejected` returns exit 2. Stop and check the interpreter, wheel, source checkout and original pins. If the issue is a retained result, follow [offline recovery](PARTICIPANT_RECOVERY.md). Do not replace old pins with the values of an unrelated installation.

The command checks SHA-256 and size entries in the installed RECORD for the named content. The BI1 hash includes the raw release-scope file. SC1 hashes the existing canonical lock and checks normalized sources. For the full evidence archive also run `python -I -B -m bioneuron_bench.release_scope verify docs/release-scope --checkout .`. This last check covers referenced public evidence omitted from BI1. No CLI presented here authenticates an operator or the provenance of a checkout.

## Observed, source-locked exercises

All four inspected installations reported `1.0.0rc1+necd1`. Each gave byte-identical JSON on two plain inspections, matched both supplied pins and rejected a deliberately incorrect build pin. The checkout comparison used [this revision](https://github.com/mhrsdev/BioNeuron-Bench/tree/f4c9e5c62b4908317e486bbdf7a076ca30ea09c8). Future installations should record their own results.

| Installation | Package files | BI1 build SHA-256 | SC1 SHA-256 prefix | Checkout |
|---|---:|---|---|---|
| CX7 | 103 | `32004d8e6065a8f52602e990724f926149f48d80cdb68cd3f28e4cac3ba88c37` | `f69a0be59d77` | Rejected |
| CX8 | 106 | `4ab862d45c5517a083d613fdf94357d0ca30a218a4c8fa6701d701cbd1fb39e7` | `bf86a99b79ec` | Rejected |
| CP2 | 108 | `d5bc3f7ed1610d09274b407dbee68b09eceabbcada79518be43db0df6392f278` | `0a8d84d3b2a1` | Matched |
| Fresh studio installation | 108 | `f325bb1414be4ea015139720bdc162de865522c42f2306016dc6454dc63809fe` | `0a8d84d3b2a1` | Matched |

CP2 and the fresh installation shared scope `0a8d84d3b2a1904844a09f25b7162d98282f4aa00fabd0dbfd11fe276c859f50`. Their METADATA files differed. The fresh local wheel SHA-256 was `be22ac46d8441766f266048ae41a9483579bf922521a03b8b06c4305e80db8d7`. The wheel was built from the reviewed checkout, then installed offline with the studio extra and pinned dependencies. The environment passed its 19-distribution consistency check and [all 25 help routes](PARTICIPANT_COMMANDS.md). These checks did not run an evaluation. All five [synthetic fixtures](../tests/test_build_identity.py) passed.

This deliberately restricted check expects a conventional pure-Python virtual environment and an SC1-era development package. It does not cover the older published RC, operating-system wrappers, Python startup behavior, dependencies or post-check runtime changes. It assumes trusted software and stable files. Local RECORD metadata can itself be rewritten. Compare against separately retained pins.

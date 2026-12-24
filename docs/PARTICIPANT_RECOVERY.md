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

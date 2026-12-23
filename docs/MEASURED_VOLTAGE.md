# DB2 · Measured mouse current-clamp validation

Public development evidence. [The general specimen calculator](../bioneuron_bench/science.py) accepts caller-provided arrays. It cannot establish units, sampling alignment, specimen identity or held-out separation. DB2 requires pinned experimental files and a locked calibration record. The [synthetic location assay](DENDRITIC_CONTROLS.md) remains separate. These recordings do not supply matched isolated and paired spine conditions.

### Source and partition

[20250630_AIBS_Patchseq_Mouse](https://doi.org/10.48324/dandi.001455/0.250625.2239), Gonzalez, Sorensen, Gouwens, Wang, Mallory, Budzillo, Dalley, Lee, Gliko, Kuo, Mann, Jarsky and Allen Institute for Brain Science (2025), DANDI Archive, version 0.250625.2239, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Whole-cell recordings from mouse visual cortex slices. Modified here by selecting windows, scaling units and summarizing prediction errors. No source arrays redistributed. The [archive metadata](https://api.dandiarchive.org/api/dandisets/001455/versions/0.250625.2239/) and linked assets provide the original citation and SHA256 values. No affiliation or endorsement implied.

Four public assets were fixed using the first occurrence of four distinct subject identifiers in the initial API page, before voltage inspection. The order of later API results need not match. The table is authoritative. This is convenience sampling, not a randomized cohort.

| Partition | Subject | Session | DANDI asset and SHA256 |
|---|---|---|---|
| Calibration | 1005590371 | 1006178448 | [f973c050-045b-4f48-a132-5a934477f65b](https://api.dandiarchive.org/api/assets/f973c050-045b-4f48-a132-5a934477f65b/) `545341690b6f7b7e86f0e049f45ba4ca9b277197cac2271a7c004c95b68d6532` |
| Calibration | 1005590381 | 1006380781 | [97b9da4e-1e22-44cf-8e96-f130e516f673](https://api.dandiarchive.org/api/assets/97b9da4e-1e22-44cf-8e96-f130e516f673/) `b69363e61f3c60f248cfe16d3f29ea17a12a9bbc3a245686875ac2b0a542318c` |
| Held out | 1009188948 | 1010665064 | [34b637ba-dfb0-4b63-8a61-ae7baf99c384](https://api.dandiarchive.org/api/assets/34b637ba-dfb0-4b63-8a61-ae7baf99c384/) `72839ff748540409a8644a1ad82dadbd35533d440b4531289801d3d9f4755f3c` |
| Held out | 1009188957 | 1010965663 | [457f8194-8075-4fbd-ac8f-996410405b74](https://api.dandiarchive.org/api/assets/457f8194-8075-4fbd-ac8f-996410405b74/) `f94673c711bb68b0753ba1353db40f8b53c5fee5f6dc9ac4577d166bfae8fa2a` |

### Metadata inspection allowance

Before the numerical protocol, inspect **only the first calibration file** for current-clamp collection names, stimulus descriptions, type, subject, sweep and electrode references, units, offsets, scale attributes and timing metadata. No voltage DATASET VALUES, sweep outcome filtering, held-out inspection or model fitting. The evaluator must use [NWB conversion followed by offset](https://nwb-schema.readthedocs.io/en/stable/format.html) and distinguish [current-clamp commands from voltage-clamp commands](https://pynwb.readthedocs.io/en/stable/pynwb.icephys.html). File-level integrity checking necessarily reads opaque bytes. Semantic access is limited to the declared phase. The measured voltage protocol and control choices will be recorded below before model fitting.

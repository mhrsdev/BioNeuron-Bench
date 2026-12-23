# Release candidate · distribution and evidence

Use the tagged source for the exact development record. The published package is `bioneuron-bench` version `1.0.0rc1`, corresponding to Git tag `v1.0.0-rc.1`. This candidate is a prerelease. Participants cannot obtain official eligibility from this distribution.

## Download and verification

[Release page](https://github.com/mhrsdev/BioNeuron-Bench/releases/tag/v1.0.0-rc.1) · [Source checkout archive](https://github.com/mhrsdev/BioNeuron-Bench/releases/download/v1.0.0-rc.1/BioNeuron-Bench-v1.0.0-rc.1.zip) · [Python wheel](https://github.com/mhrsdev/BioNeuron-Bench/releases/download/v1.0.0-rc.1/bioneuron_bench-1.0.0rc1-py3-none-any.whl) · [Development examples](https://github.com/mhrsdev/BioNeuron-Bench/releases/download/v1.0.0-rc.1/development-evidence.zip) · [Source inventory](https://github.com/mhrsdev/BioNeuron-Bench/releases/download/v1.0.0-rc.1/EVIDENCE.json) · [File digests](https://github.com/mhrsdev/BioNeuron-Bench/releases/download/v1.0.0-rc.1/SHA256SUMS)

Check the downloaded file against SHA256SUMS before unpacking. Use `sha256sum` on Linux or `Get-FileHash -Algorithm SHA256` on Windows. The inventory records each tracked file digest and source commit. Digests on a single release channel help identify accidental changes. Independent trust in the exact version requires an external record of the expected digest or commit.

The wheel contains the package and its ten JSON Schemas. The source archive adds the review tools in `audit/`, tests, reference data, examples, and documentation. Use the checkout for commands that read project files. The separate development archive contains synthetic reports and an earlier submission example. For complete working links open the corresponding files under the source checkout.

## Replay review

From the checkout with dependencies installed, run the following commands.

```sh
python -B -m unittest discover -s tests -v
python -B -m audit.rc_controls
python -B -m audit.compute_budget
python -B -m audit.compute_fixed_input
python -B -m audit.s1
python -B -m audit.extreme_archive
```

The [control replay](../audit/rc_controls.py) checks signed means from [composition and spatial](COMPOSITION_SPATIAL.md) counts, panel sizes of the [causal streams](CAUSAL_STREAMS.md), address loads and positive solver counts for [address composition](ADDRESS_COMPOSITION.md), and raw and signed means plus saturation of [margin-based controls](MARGIN_CONTROLS.md). It does not independently reconstruct every stream.

The [observation-budget replay](../audit/compute_budget.py) and [fixed-input replay](../audit/compute_fixed_input.py) regenerate inputs and decisions by separate vectorized implementations. The second uses 512 contraction steps for its reference. The offline rotated controls need a pilot. Matching observation counts alone does not equalize controller cost. No energy measurement is available.

The [synthetic arithmetic review](../audit/s1.py) independently checks 15,000 profiles and the proposed BNS13-D1 example. The [weak-category cap](BNS13_SENSITIVITY_RESULTS.md) can erase meaningful differences. It has no official standing. The historical five-index runs are development evidence only. Even passing the [20-world checks](ADMISSION.md) cannot substitute for independent adjudication.

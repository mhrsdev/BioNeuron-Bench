# DB1 · Where does the nonlinear response occur?

Public registration. The [earlier six-pair check](../bioneuron_bench/science.py) observes the final trace and its toy implementation ignores the site number. DB1 adds **directly observed site and branch responses**, independent amplitude interventions and matched nonlinearities at three locations. This is a software calibration in arbitrary response units. No official score, empirical specimen, synapse claim, experimental mV error or BNS input.

[Polsky, Mel and Schiller (2004)](https://doi.org/10.1038/nn1253) compared focal stimulation at different dendritic locations in rat neocortical neurons. [Araya et al. (2006)](https://pmc.ncbi.nlm.nih.gov/articles/PMC1693855/) studied spine-neck filtering with uncaging and recordings in mouse visual cortex. These motivate location controls and the distinction between a local and a downstream measurement. The equations, inputs and tolerances here are original engineering fixtures, not fitted quantities from either paper.

## Preregistered construction

* Twenty public parameter draws, NumPy default_rng([794123,index]) with indices 0–19. Each draw samples one shared decay constant uniformly in 4–8 ms and a random binary choice per starting site to choose a target on the opposite branch. Pair calibration and controls within draw. No biological sample or population inference.
* Four sites (0–1, 2–3) on two branches. Each site in turn receives a pulse at 10 ms. The second pulse is at that site, the other site on that branch, or the selected site on the other branch. Lag 0, 3 or 15 ms. Vary both amplitudes independently over .5 and 1, and measure each isolated pulse and no input as counterfactuals. Also reverse the input list with the same physical timestamps. No duplicate or simultaneous events may be silently dropped. Reset to rest for each probe.
* Seven channels over 0–60 ms inclusive in .5 ms increments: four site responses, two branch responses and final output. For each causal pulse add amplitude × exp(−elapsed/tau) at its site. Sum sites by branch, then pool the branches. Compare linear, site saturation, branch saturation, branch facilitation, pooled saturation and pooled facilitation. At the named level only apply h(x) = x ± .5 max(0, x−1), using minus for saturation. Thus all six controls match every isolated pulse exactly. Seventh adversarial control routes each odd site to its even sibling before linear integration. Its pooled response still matches the linear reference.
* Subtract the resting trace, then subtract both aligned singles from each pair. Preserve signed residual at second onset, maximum absolute residual and signed area (rectangle sum × .5 ms). Assess each site's addressability by whether individual activation affects only the requested local trace, and whether changing just one amplitude changes other local channels. Log branch and final residuals separately. Include response and protocol digests and all response denominators.
* Primary contrast: mean same-branch distinct-site minus opposite-branch **final** signed residual at second onset for synchronous unit pulses, paired within draw. Also report the same contrast for local branch readouts at the first branch, lags and dose strata, and same-site response. A pooled nonlinearity can yield a large pair residual without a spatial contrast. The pooled and linear controls must have zero primary contrast, the branch controls ±.5 and site saturation only a same-site interaction. Require linear additivity, matched non-aliased singles, correct local addressing except in alias, determinism, arrival-order invariance and expected time-course attenuation. Verify within 1e−10. Report descriptive whole-draw bootstrap intervals with 10,000 resamples. No claim of identifying arbitrary mechanisms from these responses.
* One bounded installation run per pinned implementation, CPU only, one numerical thread, 120 s per command. Test an exported standalone example implementing branch facilitation in a fresh process and require matched readouts. Unsupported channels, invalid shapes, nonfinite or inconsistent output, baseline drift and omitted declared probes must never be interpreted as successful evidence. Separate unit tests outside the panel, instrumented reference controls and independent review. Wall time, sampled RSS and call counts are descriptive. Energy, GPU and physical operation counts unavailable. No model import via user-supplied path.

## Observed software controls

[Registered source](https://github.com/mhrsdev/BioNeuron-Bench/commit/5f2ff91db740ba9050763bc73e64566dc3c5752f) and [data](extreme-demo/db1.json). Six separate tests cover repeated stimuli, complete channels, finite output, unstable baselines, causality, order and baseline subtraction. All passed. The installed external starter and independent package implementation matched across all 20 parameter draws, including the seven-channel trace digests for 9,180 calls. The starter evaluates only the facilitating branch example.

**Two sites on one branch are insufficient to localize a nonlinear response.** A nonlinear pooled output yields exactly the same sibling residual as a nonlinear branch in these fixtures. Stimulating opposite branches separates them. Table values are signed pooled residuals at second onset for synchronous unit pulses. The paired contrast subtracts the third column of responses from the second.

| Fixture | Same site | Sibling | Other branch | Contrast |
|---|---:|---:|---:|---:|
| Linear | 0 | 0 | 0 | 0 |
| Site saturation | −0.5 | 0 | 0 | 0 |
| Branch saturation | −0.5 | −0.5 | 0 | −0.5 |
| Branch facilitation | +0.5 | +0.5 | 0 | +0.5 |
| Pooled saturation | −0.5 | −0.5 | −0.5 | 0 |
| Pooled facilitation | +0.5 | +0.5 | +0.5 | 0 |
| Misaddressed linear | 0 | 0 | 0 | 0 |

The synchronous contrasts are identical in all draws, so the intervals collapse to the point values. At sibling sites with unit pulses the branch facilitation contrast declined to 0.29839 [0.28525, 0.31104] at 3 ms and 0.04155 [0.03324, 0.04995] at 15 ms. Branch saturation had the opposite sign. For these analytic fixtures the onset term for coincident integration is ±0.5 × max(0, a exp(−lag/tau) + b − 1). These intervals describe only the chosen draws of tau. An observed residual cannot establish a specific ion channel, voltage spike or anatomical mechanism.

The misaddressed fixture has the same pooled response as linear summation, but only **240 of 480** isolated pulses activate just the requested site. Only 1,410 of 2,880 one-amplitude changes affect the intended site, versus 2,880 in each correctly wired fixture. The same counts hold for keeping all other sites unchanged. Check both measures together. A silent local trace can show no off-target changes while failing to respond to the intended stimulus.

### Read the evidence

* The 36 strata cross three placements, three delays and four amplitude pairs. For each stratum `measurements` averages over four starting sites. The `fields` list identifies branch and final onset residuals, maximum absolute residuals and signed area in arbitrary response units × ms.
* `contrasts` is indexed first by the twelve delay-dose combinations, delay outermost, then by first-branch or pooled readout. Each is a paired bootstrap interval for the signed onset difference. `addressed` counts 24 individual activations per draw. `changed` and `isolated` count 144 interventions per draw, varying one amplitude at a time with the other fixed.
* Each arm uses 459 calls per draw: three baseline checks, 24 singles and 144 pairs tested three ways (original, repeated and order-reversed). The seven controls together used 64,260 calls, with a 4.79 s local panel timer and maximum sampled RSS of 47,345,664 bytes. The separate starter took 0.51 s. These include checking and exclude final serialization. RSS sampling at draw boundaries does not bound transient peaks. The external JSON is retained locally, with its canonical digest and observed source hash in the public receipt.
* No physical voltage, current, spine neck, conductance, spatial cable, refractory dynamics or measured cell reference enters the assay. The artificial response is instantaneous with synthetic decay. Declared indices do not establish that two biological spines act independently. The candidate must still be tested against empirical records with specified stimulation, timing, location, measurement uncertainty and a held-out split before any biological comparison. Neither the unitless contrasts nor the exact fixture agreement can populate the [BNS13](BNS13_PROTOCOL.md) spine-voltage error field.

## Run the assay

Install the [pinned source](https://github.com/mhrsdev/BioNeuron-Bench/commit/5f2ff91db740ba9050763bc73e64566dc3c5752f) in a fresh CPython 3.12 environment. Work in an empty directory outside the checkout.

```sh
python -m pip install "bioneuron-bench @ https://github.com/mhrsdev/BioNeuron-Bench/archive/5f2ff91db740ba9050763bc73e64566dc3c5752f.zip"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -I -B -m bioneuron_bench.dendritic init learner.py
cat learner.py
# Review the complete script before executing local code.
python -I -B learner.py --out external.json
python -I -B -m bioneuron_bench.dendritic panel --external external.json --out db1.json
```

For a custom implementation, **copy and edit the exported script**. Call that copy with a fresh `--out` name. Its own JSON reports the diagnostic. The panel command is intentionally restricted to checking the unchanged example. Verification compares locally recorded bytes and exact aggregate and trace digests from both implementations. It does not load a submitted script or authenticate its execution.

The trusted callable receives `trace(tau_ms, pulses)`. Each pulse is an immutable tuple `(site, onset_ms, strength)`. Supply a fresh response on each call and accept an empty tuple. Return a finite real array of shape (7, 121), sites 0 through 3, branches 0 and 1, then pooled output. Time advances by 0.5 ms per column, beginning at 0. Keep repeated simultaneous events distinct and use timestamps rather than list order. Inputs include the artificial decay constant and explicit grouping convention. No unobserved local measurements may be inferred from the pooled response and represented as direct observations.

The example tests access to named local channels. Connectivity and measurement authenticity still require independent review. In particular a real spine model might couple adjacent channels, so exact local isolation in these synthetic controls is **not** a target for biological agreement.

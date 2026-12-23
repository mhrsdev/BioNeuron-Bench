# EM2 · Paired observer effects

The [EM1 findings](NEC_METER.md) include observer costs. A high observer CPU time alone does not establish how much the observer slowed the child. This separate engineering registration tests the incremental effect of repeated process inspection under a shared synchronization protocol. It does not adjust historical timings, produce an efficiency score, validate energy or certify a release.

## Fixed contrast

Each pair uses fresh processes and the same deterministic workload. The child receives no sampling assignment. Both conditions use the same isolated interpreter launch, 5 ms nominal parent sleep between file checks, 1 ms nominal child barrier check, PID and implementation handshake, and parent snapshots at readiness and completion. ON adds EM1 process RSS and descendant probes on each poll while waiting for ready and done. OFF retains timing, barrier snapshots, process exit checks and file polling but no repeated inspection. This estimates the incremental observer effect. It is not a fully unobserved baseline.

Run ten consecutive NEC pairs, then three separate optional synthetic RG1 verifier pairs. Use the same time-invariant EM1 workloads and a single temporary pinned fixture shared across verifier pairs. No model, score or gate changes. For each workload independently use NumPy default_rng([81642, number of pairs]). Randomly permute a vector with floor(n/2) ON-first assignments and the rest OFF-first. Keep every paired trial. Compare exact activity receipts and reject any mismatch. No one-sided retesting, timing-based selection, warm-up exclusion or optional stopping.

Primary endpoint is the paired percentage difference 100 × (ON/OFF − 1) in child-monotonic elapsed time wrapped around the workload only. Show the median and full range of paired values and a 10,000-resample paired percentile interval for the NEC median (NumPy seed 81643). The three verifier pairs are descriptive only. Report order-stratified medians, row-level data and the signed median differences in child elapsed time, child process CPU over work, parent-observed barrier time, spawn to exit, parent process CPU and ready time. Summarize the parent sampling gaps, including OFF's lack of intermediate observations. No subtraction of observer CPU from child time.

## Memory and capabilities

Record ready RSS, completion RSS, highest observed RSS through completion and OS process-lifetime high-water at both barriers when supported. Report the signed gap between completion high-water and sampled peak, relative to high-water. Separate the OFF endpoint-only gap from the ON gap. Preserve discrepancies of either sign. OS lifetime memory includes imports and may be measured on a different clock from sampled RSS. Neither observation establishes a hard memory bound or model-only allocation.

Record actual capabilities for underlying OS high-water, parent CPU, direct-process child CPU, I/O, polling and endpoint sampling, plus limits on descendant detection, GPU attribution, metered energy and isolation. Null means unavailable. Do not derive energy from time or the observed CPU load.

One numerical thread per process. Run only trusted public package code and synthetic verification data. Use the existing EM1 child checks, reject observed descendants, observed or OS-reported peaks ≥512 MiB, negative CPU deltas and fingerprint mismatches. Use a 180-second outer watchdog and fail closed on any incomplete pair. Barrier-only observations can miss transients. Keep primary measurement separate from other scheduled heavy work. Preserve CSV, JSON, Markdown and static HTML alongside the reviewed registration. Off-panel checks precede source lock and the single local paired run. CI independently checks NEC only.

## Observed effect on one Windows host

[Registration ea28424](https://github.com/mhrsdev/BioNeuron-Bench/blob/ea28424a210019b571f0202819be97ca46fbc953/docs/NEC_OBSERVER.md) and [source 2fe80d4](https://github.com/mhrsdev/BioNeuron-Bench/blob/2fe80d4f38f37dc44547ac08d6b035316a690ff6/bioneuron_bench/nec_observer.py) preceded one paired run. See the [report](nec-observer-example/report.md), [HTML source](nec-observer-example/index.html), [trials](nec-observer-example/trials.csv) and [paired differences](nec-observer-example/pairs.json). All 26 launches completed. Activity digests matched across the 20 NEC processes and separately across six synthetic verifier processes.

| Median of paired differences, ON minus OFF | NEC, 10 pairs | RG1 verifier, 3 pairs |
|---|---:|---:|
| Child work change | +2.546% | +3.595% |
| Child work elapsed, ms | +11.329 | +363.362 |
| Child work CPU, ms | +15.625 | +343.750 |
| Parent barrier elapsed, ms | +21.803 | +375.198 |
| Ready elapsed, ms | +18.178 | +7.583 |
| Spawn to exit, ms | +28.095 | +414.958 |
| Parent CPU across launch, seconds | +0.703 | +8.203 |

The NEC median child effect interval was −0.151% to +4.552%. The data are compatible with no added child latency. ON first yielded +0.116% and OFF first +3.299% within the respective five-pair groups. The extra observer CPU work was substantial, but it runs concurrently and cannot be subtracted from the child measurement. The median of differences is generally different from the difference of the reported mode medians. The three verifier effects ranged from −2.221% to +7.370%. There is no reliable estimate of a general verifier slowdown from three pairs.

Median shortfall against the OS high-water reading on NEC was 0.00% ON and 6.66% OFF. Four of ten ON launches still had nonzero shortfall. For RG1 the median was 13.58% ON and 55.22% OFF. One ON sample missed 46.71% of that run's OS peak. Median maximum ON gap was 22.46 ms for NEC and 35.52 ms for the verifier. The observer cannot certify a hard memory limit. The OS reading can include setup peaks outside the work interval.

On trusted hosts with a native process high-water counter, retain that counter alongside lighter barrier measurements for timing work. Keep sampled trajectories when phase attribution matters and report the observer cost separately. This recommendation is specific to these workloads and this host. It does not authorize disabling security monitoring or resource containment. Platforms without a supported lifetime counter must leave its value and gap unavailable.

## Reproduction

With single-thread numerical settings, a fresh output folder and a 180-second watchdog, use the following for the core tests and NEC only.

```sh
python -B -m unittest discover -s tests -p test_nec_observer.py
python -B -m bioneuron_bench.nec_observer --out em2-local
```

For the combined run, use the [temporary fixture procedure](NEC_METER.md#reproduction) once, substituting `bioneuron_bench.nec_observer` for `bioneuron_bench.nec_meter` with a fresh directory. Keep the temporary fixture unchanged until all subprocesses complete. Timing and OS counters are environment dependent. The optional fixture produces new ephemeral signing material per run, so verifier receipts must agree within a run only. No phase here measures energy. All [release prerequisites](NEC_DISCLOSURES.md#remaining-release-gates) still apply.

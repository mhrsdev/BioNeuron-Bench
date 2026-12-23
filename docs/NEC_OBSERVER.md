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

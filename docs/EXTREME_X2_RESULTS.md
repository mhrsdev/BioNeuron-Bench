# X2 | What changes when learned state is damaged?

[Design](EXTREME_X2.md) · [Source 0c930fd](https://github.com/mhrsdev/BioNeuron-Bench/commit/0c930fd60da3a7240531c1f4f39d1942fa779bf9) · [Raw stages and paired intervals](extreme-demo/x2.json)

Under partial teaching, changing one low bit in each of eight learned table entries reduced direct composition accuracy from **320/320 to 67/320**. The mean paired drop was **79.06 percentage points**, with a descriptive 95% whole-world interval of 76.88–81.25. This is the first 64 direct probes per world after intervention, all in stage 3, after 1,088 predictions from reset. The eight mutations affect half of context A's 16 entries. Each probe composes eight operations. A changed mapping can affect several steps or cancel later.

| Teaching | Stage 3 control → fault | Stage 4 control → fault | Stage 12 control → fault |
|---|---:|---:|---:|
| Full | 100 → 20.94% | 99.06 → 99.06% | 100 → 100% |
| Partial | 100 → 20.94% | 98.13 → 98.13% | 100 → 100% |
| None | 25 → 25% | 26.25 → 26.25% | 27.50 → 27.50% |

Pre-intervention state, prediction history and label-release schedules matched every pair. Both taught arms used all 16 A mappings successfully at the intervention. The fault damages an explicit memory table in software. With teaching disabled unknown entries still map to the zero fallback after mutation. Their bytes remain different, despite the same observable answers.

### Re-exposure

The next stage contains 256 additional practice observations before its probes. Context B then has probability .25. Both contexts are named in the observation. In the full and partial conditions, stage-end states converged byte-for-byte by stage 4 in every world. The intervention is erased by ordinary supervised overwriting. This does not establish autonomous repair or tolerance to physical synapse damage. One intact latent skill is not evidence of stable learning during arbitrary changes.


Across five partial lifetimes per arm, 10,656 of 15,360 practice labels were selected, 2,140 were dropped and 8,516 were delivered after three more predictions. The paired control and damaged runs used the same masks. Each lifetime processes 4,608 events across 12 continuous stages. The 64-byte model state excludes evaluator buffers and the delay queue. Maximum sampled process memory across lifetimes was 39.53 MB. The longest measured lifetime took 25.32 ms, excluding data generation. Energy, GPU and operation counts are unavailable and combined scoring is disabled.

Run `python -B -m bioneuron_bench.extreme_fault --out x2-local.json`. Compare the hashes and paired contrasts, allowing timing and resident memory to vary. The pressure here is repeated invocation of table entries, with cue-driven context changes. The experiment has no hidden neural dynamics.

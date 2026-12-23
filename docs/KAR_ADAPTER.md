# KAR-S | Separate supervised connection exercise

This small public extension leaves the [six reference conditions](KAR.md) unchanged. Its purpose is to test integration with a conventional incrementally trained network. No cross-panel aggregate or official score is defined.

Use the first 100, 1,000 and 10,000 facts of the same five development worlds, in the same order. For each use a paired public model seed from (204, 753, 521, 109, 408), selected independently of fact construction. Test two arms on each world, identical except for authorization to release current labels. In supervised mode commit one bit, then release the teacher bit and perform one local readout update. In frozen mode withhold every label. Never release probe outcomes. No unsupervised or reward evidence follows from either arm.

Encode each pair of attributes into 28 signed input lines. Apply a fixed dense 28 × 128 Gaussian projection scaled by sqrt(28), then tanh, then one learned linear threshold at zero. On an error add (target − prediction) times the hidden activity to the readout. Start readout weights at zero. All weights and learned state count, including the fixed projection. Use CPU NumPy float64 and one BLAS thread. There is no external associative store or keyed replay. The hardwired grammar and reversible recoding remain explicit evaluator-side aids for reasoning diagnostics. They consume only the predicted bits. No claim of biological realism, self-taught grammar or language understanding follows.

Record A–I, cold probes, paired calibration, prediction counts, timing and serialized size. Restore from bytes into another adapter instance and compare every answer. This in-process clone is a weaker check than J. J remains unsupported. No complete KAR index is computed. Report both arms, all worlds and initial competence with no outcome-based exclusions. Primary endpoint is the paired supervised minus frozen exact A accuracy by stage. Apply the existing whole-world bootstrap. No search, alternative seed selection or rerun to improve accuracy.

## Connection results

[Source lock](https://github.com/mhrsdev/BioNeuron-Bench/commit/2ac4de68) · [Thirty stage records](kar-example/association.json) · [Adapter example](../MODEL_ADAPTER.md)

Run `python -B -m bioneuron_bench.kar_adapter --out association.json` with a fresh output filename.

| Facts | Frozen | Trained | Paired difference pp (95% interval) |
|---:|---:|---:|---:|
| 100 | 48.20% | 64.00% | 15.80 (11.00–20.20) |
| 1,000 | 49.42% | 53.84% | 4.42 (2.84–5.96) |
| 10,000 | 50.118% | 50.508% | 0.39 (−0.098–0.882) |

At 100 examples, supervised updates improved immediate recall. At 10,000 the interval includes zero. The finite readout did not maintain the earlier gain over the longer stream. The serialized connection payload is 29,696 bytes, including the projection but excluding constant index wiring, Python objects and temporary activation arrays. The output receipt includes the unsupported J marker. The limited profile provides no overall KAR result.

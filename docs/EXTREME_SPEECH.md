# Local waveform prefixes

Optional development interface for already reviewed [Speech Commands](https://arxiv.org/abs/1804.03209) recordings. See [TensorFlow's catalog](https://www.tensorflow.org/datasets/catalog/speech_commands) for the separate packaged task. This loader defines a local selected-word control. Do not compare it with a different label inventory, silence policy, split or official evaluation. Only synthetic file fixtures were run. No real-audio score or BNS is claimed.

Provide disjoint training and development manifests. The loader never downloads, enumerates directories, extracts archives or takes a test manifest. The caller must verify source, terms, participant permission, speaker-group identity, declared words and original split externally. Hash equality verifies bytes, not licensing or independence. Do not include clips or speaker identifiers in published outputs.

```python
from bioneuron_bench.extreme_speech import Clip, evaluate

# Pairs come from reviewed local manifests. Paths use word/speaker_nohash_take.wav.
train = [Clip(name, digest) for name, digest in training_pairs]
dev = [Clip(name, digest) for name, digest in development_pairs]
results = evaluate(factory, root, ("no", "yes"), train, dev,
                   model_seed=12331, order_seed=3817)
```

The module checks SHA-256 pins, simple relative names, PCM format, unique decoded waveforms, speaker separation by filename key and word coverage. It uses mono PCM16 at 16 kHz of length at most one second, divides by 32768 and right-pads silence. Prefixes start at sample zero. The adapter sees only a copied waveform prefix, without the filename, other suffix samples, speaker key, feature extraction or voice activity alignment. Use trusted immutable local files. Different text keys for the same speaker or transformed duplicates require external audit.

Reinitialize the model independently at 800, 1,600, 3,200, 4,800, 8,000 and 16,000 samples. Predict before feedback on training examples. Supply no development feedback. The same shuffled order is used across prefixes. Each call reports one paired run. For independent exploration precommit at least five separate order and model seeds, keep speaker groups intact for uncertainty and compare prefixes within speaker. This helper does not establish independent cohorts, real-time performance or generalization.

# AS1 · Next-symbol forecasting without an extra drive

Development registration. [TS2](TEMPORAL_STREAM.md) uses a disclosed innovation. AS1 instead emits **one scalar symbol per callback**, with no innovation, label channel or query marker. The evaluator predicts the very next symbol on every transition. Independent evidence only, outside D1 and any score. All data and controls are synthetic and public.

## Stream

At each level L = 1…12 and world 0…4 use CPython 3.12 Random with base seed 1054000 + 100 × world + level. Each trajectory has 256 blocks. Each block contains L+1 independent uniform permutations of 0,1,2,3, followed by one response symbol. The visible raw stream is continuous, without delimiters. Programs know the block length and initial alignment. Keep one instance across blocks. No control sees the hidden table, future symbols, world seed, condition, scoring times or correctness. Every symbol including the last must receive a Python integer answer 0–3. The final guess has no successor and stays unscored.

The first member a of the first permutation and the first member b of the last permutation form an ordered context. Sample one hidden Latin square uniformly from all 576 order-four squares in lexicographic row-major order. Each row and column is a permutation of all four values. On the **fixed** stream append the entry at (a,b). On the **fresh** stream append an independent fair draw instead. Use the base seed for the square index, seed + 100000 for permutations and seed + 200000 for independent responses. Match every permutation across conditions. Prior response histories necessarily differ. The population law and clock are disclosed. The current rule is not supplied. No primitive or past result from another task enters the generator.

## Solvability, uncertainty and shortcuts

Given the table, response prediction is deterministic on fixed streams. The table can be recovered by consistent elimination or by observing a response for each pair. On fresh streams the response stays conditionally uniform, even given the whole past. Every single permutation position is marginally independent of the response in both populations. The multiset of **all** pre-response symbols in a block is identical. Access to the two ordered positions together is informative. The best expected accuracy given an unordered pair and a known fixed table is (10 + s)/16, where s counts unordered distinct pairs with equal transposed entries. Report this value for every table, including possible symmetry. This bound does not constrain additional order information or finite-sample variation.

Use six matched streaming controls. (1) A uniform consistent-table predictor enumerates all squares. Predict the lowest modal response before outcome arrival, discard inconsistent squares only on observing the subsequent symbol, and predict zero when none survive. Track singleton, ambiguous and exhausted candidate states separately. (2) An empirical mode per ordered pair. (3) The same mode per sorted pair. (4) A mode indexed only by the first member a. (5) A global past-response mode, equivalent to using the constant bag under this clock. (6) Cycle by completed block count modulo four. Use lowest-index ties. All share a position-aware filler rule that selects the lowest unseen value in a permutation, or zero at a fresh permutation. This makes the all-transition task partly predictable even on fresh streams. Under uniform permutations the expected success per four positions is (1/4 + 1/3 + 1/2 + 1)/4. Always show the 256 response forecasts separately.

## Prespecified execution

* Public factory receives the number of groups. Its step method sees the current symbol and nothing else. Log decisions before exposing the next symbol. No reset within a stream. A constructor may declare unsupported with null counts. Reject invalid predictions, source exposure drift, empty consistent-table set on a fixed stream or errors where only one matching table remains on the fixed stream. Verify all 576 tables independently for row/column balance, and verify shared permutation exposures and identical non-response performance across controls. Never discard a symmetric or hard world.
* Report all transitions, response confusion, first 16 and subsequent 240 response accuracies, first and repeated ordered-context counts, prefix and reply hashes, and candidate uncertainty before every response. Report means and descriptive paired 95% intervals by level for fixed and fresh accuracy, fixed minus fresh and ordered minus sorted, using all 3,125 size-five resamples of worlds with replacement, sorted indices 78 and 3046. No independent-symbol inference. Slot timing, specific roles and hypothesis class are known priors. This is not open-domain prediction or proof of learned causal structure.
* Freeze source and off-panel tests before one registered run, one CPU thread, 120-second supervisor timeout. Report actual command counts, harness duration and process peak working set separately. Model memory, GPU attribution and energy unavailable. Keep the deterministic receipt and the prior coverage evidence unchanged apart from updating the evaluator fingerprint.

## Results

[Preregistered design](https://github.com/mhrsdev/BioNeuron-Bench/blob/f845b17d65a978d7113bd82a74cba40ac9743a9e/docs/AUTONOMOUS_SEQUENCE.md) · [frozen source](https://github.com/mhrsdev/BioNeuron-Bench/blob/9af2f504603dedb6052bdd4b26aaad81758f512f/bioneuron_bench/autonomous_stream.py) · [deterministic output](extreme-demo/autonomous.json)

**On the critical response positions, the consistent-table procedure got 98.59% on fixed streams and 24.73% on fresh streams. Across every transition those rates were 53.57% and 51.18%.** Most transitions belonged to the permutations. Their predictable structure dominates the all-transition average. The timing of the scored response is inferable from known alignment, even though there is no explicit marker.

Each entry is a count of correct next-symbol decisions. The first two columns cover every transition and the others isolate the critical response positions. Each stream contributes 256 critical positions but longer streams contribute more to the transition total.

| Procedure | Fixed, all 476,100 | Fresh, all 476,100 | Fixed, critical 15,360 | Fresh, critical 15,360 |
|---|---:|---:|---:|---:|
| Consistent tables | 255,033 | 243,687 | 15,144 | 3,798 |
| Ordered empirical | 254,529 | 243,694 | 14,640 | 3,805 |
| Sorted empirical | 250,958 | 243,652 | 11,069 | 3,763 |
| First role only | 243,796 | 243,727 | 3,907 | 3,838 |
| Bag | 243,775 | 243,695 | 3,886 | 3,806 |
| Cycle | 243,794 | 243,708 | 3,905 | 3,819 |

* **Learnability.** All 60 fixed streams eventually visited every ordered pair. Of the 960 first visits, 744 responses were predicted correctly by the disclosed table family versus 240 by the empirical ordered table. Both had 14,400 correct predictions on the 14,400 repeats. These are first visits to pairs within a fixed rule, not transfer to an unknown family. Separately, over the first 16 blocks of each fixed stream, the counts were 744 and 494 of 960, respectively.
* **Ambiguity.** Before each fixed response, the candidate set had one member on 14,834 occasions and more than one on 526. None were empty. Several candidate tables can agree on a given answer. On fresh streams, 15,113 candidate sets were empty, seven had one member and 240 had more than one. A singleton therefore does not ensure correct predictions outside the hypothesis class.
* **Order.** The expected unordered ceiling averaged 74.27% across sampled tables. Eight of 60 draws were symmetric, so order was dispensable for those tables. None were excluded. The empirical ordered-minus-sorted gap at level 12 was 27.34 percentage points on fixed streams (descriptive interval 22.42–32.50) and 0.08 points on fresh streams (−2.19 to 2.50). The ceiling assumes a known table and describes an expectation, not a guaranteed finite-sample limit.

All controls shared 239,889 correct noncritical predictions out of 460,740 within each condition, about 52.07%. The acquisition made 5,713,920 calls and scored 5,713,200 transitions across the six procedures. On the local Windows installation generation, checks, scoring and writing used 11.895 seconds elapsed, 11.859 seconds CPU and 38,961,152 bytes peak process working set. These costs include explicit table storage, counters and the harness. No per-model physical comparison, biological interpretation, accepted score or claim of arbitrary sequence induction follows.

## Trusted Python path

The caller supplies the factory directly. A fresh object receives only the group count at initialization and then one integer per step. The current symbol becomes available only after the preceding guess is scored. Raising `bioneuron_bench.api.Unsupported` in the constructor marks that capability unavailable. Later errors fail evaluation. A trusted local example simply repeats the current symbol.

```python
from bioneuron_bench.autonomous_stream import evaluate

class Repeat:
    def __init__(self, groups):
        pass
    def step(self, x):
        return x

print(evaluate(Repeat, level=1, world=88, condition="fixed"))
```

Use levels 1–12, worlds 0–4 and both `"fixed"` and `"fresh"` for the full schedule. There is no innovation argument. Public data and a trusted process do not defend against programs designed to reconstruct generator draws or inspect evaluator state.

```sh
python -B -m unittest discover -s tests -p test_autonomous_stream.py
python -B -m bioneuron_bench.autonomous_stream replay-as1.json
```

Use a new output file and matching CPython 3.12. The receipt SHA-256 is `fd15555cddb2f5ccdc092487b5412c08399476a864ffd8964e3fa4a321d33c6a`. Each tape digest hashes symbols in order, one byte per value. Prefix digests omit response symbols. Prediction digests include the last unscored guess. The `candidates` list counts possible tables before each critical response. [Coverage](RELEASE_SCOPE.md) remains unchanged.

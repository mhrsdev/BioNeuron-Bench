# NS4 · Answers with checkable evidence

Public development registration. [NS3](NEC_MATCHING.md) allowed perfect detection by union size without identifying any feasible object. This separate exercise changes both the task and its evaluation. It leaves released tasks and scores untouched.

## Observable contract

The domain is the 32 object IDs 10–41. Each compact ASCII observation is `["pick", [list0, list1, list2]]` without whitespace, with ascending allowed IDs. A valid object occurs in every list. The submitted response is one flat JSON object with exact keys `status`, `w`, `e`. Status is `none`, `one` or `many`. No latent information, feedback, family or seed reaches the check predictors.

* **None** requires an empty witness array w and 32 exclusion indices e in ID order, each pointing to a list (0, 1 or 2) excluding the corresponding object.
* **One** requires a single feasible ID in w, and the same 32 exclusions except for −1 at that ID. A feasible witness alone cannot certify uniqueness.
* **Many** requires two distinct feasible IDs in ascending order in w and empty e. With three feasible IDs any two suffice.

Require strict integer elements, no Booleans or floats. Reject duplicate, missing or extra keys, unknown statuses, oversized (>512 bytes), non-ASCII or unparsable payloads. A parsed exact envelope with recognized status scores that decision independently of the proof. Malformed proofs cannot earn full credit. Check the certificate against the visible lists alone, without comparing to a canonical proof or trusting a predicted count. Separately report correct status, correct-status valid witnesses on the one/many subsets, and certified correctness on each status and overall. No partial evidence earns certification. Equal status counts make three-way raw accuracy equal to macro recall. Chance is 1/3 for uniform guesses.

## Matched design

Eight membership cells in binary order 000–111 describe presence in the three lists. For h = 4 through 9, begin at counts (h,1,1,4,1,4,4,0), and distribute the remaining 17−h objects over the six interior cells via a uniform multinomial. Add t times (−1,+1,+1,−1,+1,−1,−1,+1) for t = 0, 1 and m. This preserves all three list sizes and pair intersection sizes across a matched triple, and fixes the feasible count at t. Require identical compact byte lengths within every triple and heterogeneous list and pair sizes within each world. Union size is 32−h+t, so it varies within a status. Measuring union, lists and pairs jointly still determines the count by inclusion–exclusion.

With NumPy default_rng(81640), construct fit then check pools, looping h in increasing order and m in (2,2,2,3,3,3). Keep the first drawn base per slot for which none of its three histograms share a family with any previous slot. Stop after 10,000 draws per slot on failure. A family is the lexicographically smallest histogram under all six list permutations and eight independent list-complement choices. Histograms already ignore object names. Match siblings may share a family within their own slot. Require disjoint unordered list keys and families across splits. Each pool holds 36 slots.

For each public fit world 120–139 and check world 140–159 use default_rng([81640, world]). In slot order, iterate the six lexicographic list orders then t = 0, 1, m. Assign objects by a new permutation of the domain to the eight cells in order per row. Shuffle all 648 rows together. Matched rows share list and pair sizes but do not share the random object mapping by construction. Keep slot metadata and paired indices scorer-side. Sampling intervals describe repeated renaming and interleaving of fixed templates only.

## Frozen controls and gates

Fit pooled majority by key on fit observations only, ties and unseen keys resolved in status order none, one, many. Use compact length, each list, each unordered pair of lists separately by position, sorted triple, family, ordered list lengths, ordered pair-overlap sizes, union size alone, parity of total ID sum, tuple of list sum parities, flattened strict inversion parity, and presentation index. Also compute a joint count-only decision by inclusion–exclusion. For every one of these statuses, try the same partial evidence strategy. Pick the smallest required IDs shared by the first two lists. For none/one point to the first excluding list among the first two or assume the last excludes by default, reserving −1 at the proposed unique ID. This may succeed without solving the last constraint. Report the effect.

Independently intersect all lists with sets and emit full evidence. Require agreement on exact feasible IDs with both generator assignments and exhaustive membership enumeration. Also issue the full solver's statuses with empty evidence. For each correct proof challenge the verifier with a false status only, one wrong required exclusion (none or one) or duplicate witness (many), and duplicate JSON keys. Require zero false certifications. Test malformed inputs, alternative valid certificates and under-specified proofs off-panel.

Precommit a single one-thread CPU run, 180 s timeout, sampled RSS limit 512 MiB, one numerical thread, no hidden evaluation. Lock source after off-panel tests and before measurement. Record template manifest, wire digests, slot counts, elapsed wall time, sampled RSS and per-world integers. Energy unmetered. Aggregate three-way status and certified rates, signed excess (accuracy−1/3)/(2/3) on status, witness rates, per-class certification, and fraction of matched triples entirely correct for status and certification. Use the existing 95% percentile interval over check worlds. Flag fitted probes with mean status at least 40%. No tuning or second run.


## Observed results

[Registration c833805](https://github.com/mhrsdev/BioNeuron-Bench/blob/c833805ab3a77cd20511477ca857dddd0cbf9df7/docs/NEC_CERTIFICATES.md) and [source lock 7c6d4e3](https://github.com/mhrsdev/BioNeuron-Bench/blob/7c6d4e323bc0bb8590e9b56b686ada31a526a529/bioneuron_bench/nec_certificates.py) preceded one measurement. The [records](nec-certificates.json) cover 12,960 fit and 12,960 check rows. All 4,320 check triples had matched list lengths, overlap sizes and compact byte lengths across statuses. The two pools shared no unordered list triple or histogram family. One family may occur for multiple siblings within the same slot. Fit used 107 distinct histogram families across 108 slot/status combinations.

**A correct status did not guarantee usable evidence.** The inclusion–exclusion rule identified every status. With the frozen partial evidence strategy, it certified 5,800 of 12,960 rows (44.75%) and only 132 of 4,320 whole triples (3.06%). The exhaustive solver certified all rows. Empty evidence with perfect statuses certified none.

Rates are percentages. The first two metrics are over all check rows. The last two require all three members of a matched triple to pass. Intervals represent repeated renamings and shuffles on these fixed templates. The grouped controls each had the reported metrics individually.

| Decision key and evidence strategy | Status [95%] | Certified [95%] | Triple status | Triple certified |
|---|---:|---:|---:|---:|
| Bytes, each single list, each pair, sorted triple or family + partial | 33.33 [33.33, 33.33] | 33.33 [33.33, 33.33] | 0 | 0 |
| List lengths or pair sizes + partial | 33.33 [33.33, 33.33] | 33.33 [33.33, 33.33] | 0 | 0 |
| Total sum parity + partial | 32.68 [31.79, 33.56] | 19.28 [18.78, 19.79] | 0 | 0 |
| Per-list parities + partial | 33.70 [32.68, 34.71] | 12.69 [12.14, 13.23] | 3.19 | 0.14 |
| Inversion parity + partial | 33.21 [32.61, 33.80] | 5.60 [5.29, 5.90] | 0 | 0 |
| Presentation index + partial | 33.35 [32.60, 34.08] | 17.11 [16.61, 17.58] | 3.80 | 0.16 |
| Union size + partial | 47.22 [47.22, 47.22] | 35.68 [35.45, 35.90] | 16.67 | 0.44 |
| Inclusion–exclusion + partial | 100 [100, 100] | 44.75 [44.32, 45.15] | 100 | 3.06 |
| Solver + empty | 100 [100, 100] | 0 [0, 0] | 100 | 0 |
| Solver + full | 100 [100, 100] | 100 [100, 100] | 100 | 100 |

Union size alone was the only fitted probe above the 40% status warning. It correctly classified 6,120 cases and certified 4,624, including all 4,320 impossible cases. The fixed distribution of h and t makes its raw performance invariant to object renaming. A union larger than 28 rules out impossibility here. Parity did not cross the warning threshold in this family. Neither result establishes a general robustness guarantee.

### What a successful certificate means

The three columns below each have 4,320 opportunities. Positive columns count correct-status feasible witnesses. For these controls, whenever the partial strategy selected valid witnesses for the correct status its exclusions were also valid. That coincidence is specific to the strategy. The verifier separately accepts a valid single witness without awarding uniqueness credit when the exclusions are absent.

| Strategy | Impossible certified | Unique witness | Ambiguity witnesses |
|---|---:|---:|---:|
| Union + partial | 4,320 | 117 | 187 |
| Inclusion–exclusion + partial | 4,320 | 753 | 727 |
| Solver + empty | 0 | 0 | 0 |
| Solver + full | 4,320 | 4,320 | 4,320 |

The partial strategy can certify **every impossible case** whenever it predicts none. If an object survives lists 0 and 1, then list 2 must exclude it on such a case. Otherwise an earlier exclusion suffices. Even a constant none decision can therefore obtain one third certified accuracy using this evidence policy, yet it cannot complete a matched triple. This is a valid externally checkable proof even if the predictor never inspected the third list while producing that evidence. Scores describe what the output demonstrates and do not reveal an internal reasoning process. Report witness and whole-triple results alongside overall certification.

The verifier rejected all 38,880 corruptions (12,960 each of wrong status, invalid proof and duplicate key). The independent set-intersection solver and exhaustive domain enumeration agreed with all generated assignments. Five off-panel tests also covered alternative valid proofs, incomplete unique evidence, malformed JSON, nonfinite constants, duplicate witnesses and invalid index types. These are bounded tests of this contract. The pilot does not validate other domains or produce an official score.

### Reproduction

Use a source checkout with one numerical thread (OpenBLAS, MKL and OpenMP limited to one) and a fresh output file. Total measurement through aggregation took 6.31 seconds, with sampled process peak RSS of 75,575,296 bytes. Energy was unavailable. Compare slot templates, wire digests, all world counts and summaries. RSS and timing are environment dependent.

```sh
python -B -m unittest discover -s tests -p test_nec_certificates.py
python -B -m bioneuron_bench.nec_certificates --out ns4-local.json
```

Run `python -B -m audit.nec_certificates` from the checkout to rebuild the 72 templates, 40 wire digests and 380 per-world score records with an independent bit-mask implementation. The audit also exercises the actual verifier on all 12,960 check cases with reverse-priority valid certificates and three separate corruptions per case.

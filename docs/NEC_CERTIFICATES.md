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

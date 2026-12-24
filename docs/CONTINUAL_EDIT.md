# CL1 • Continual correction beyond the edited item

## Preregistration

[CX1](EXTREME_CX1.md) measured recurrence of taught lookups. [KAR](KAR.md) tested a small fixed set of overwritten keys and [KX1](EXTREME_KX1.md) authorized explicit replacements. Here a single correction also changes a query that has **never received a label**. Can a system propagate a local edit to an unseen combination, preserve unrelated knowledge and retain the edit across other contexts? This synthetic public development study has no BNS, release credit or ranking. It measures adaptation given a declared family. It does not test discovery of that family from unrestricted alternatives.

### Exposure

Three separate lifetime sizes N = 10, 100, 1,000. Twenty paired worlds per size, w = 0…19. Each model gets one construction per world and condition with model seed 17001 fixed across all worlds, never the generator object. Use NumPy default_rng([851031,N,w,source]). Separate sources generate unique positive 30-bit task keys (1, draw one at a time, reject collisions), tables (2), edit and probe design (3), training order (4) and delayed order (5). No clocks, phases, score markers, edit flags or label-bearing IDs enter observations. The schedule and public seeds permit reconstruction by a malicious adapter. Trust is required.

A task maps integer row and column 0…7 to (r[row] + c[column]) modulo 8. Independently draw one length-15 vector of uniform integers 0…7 per task. First eight are row values. The remaining seven are c[1…7], with c[0]=0. Reject duplicate initial vectors within a lifetime. For each task draw a permutation of 1…7 for rows and then separately columns. The first nonzero row is edited and the second serves as the collateral control. The first three permuted columns supply distinct pre, near and far queries on both rows. Draw a uniform increment from 1…7. Apply it to the first row in the change arm, zero in the matched sham. Remaining facts are unchanged.

For each new task, randomly permute the list (0…7,0) followed by (0,1…7). Predict each of the 15 anchor values before releasing its label. Next probe an unseen pair on each designated row without teaching. Revisit the editable row at column zero, predict the old value first, then issue the new label or unchanged confirmation. Check the direct anchor and both near queries without teaching. After all tasks, visit tasks in a fresh permutation for a direct recall and both far queries. Randomly permute probe order within each block using source 4 for pre then near, source 5 for far after drawing task order. Keep column assignment and query order identical across arms. This gives 24 predictions and 16 updates per task. Only labels on anchors are ever released. No resets within a lifetime. Inferable task boundaries, repeated anchors and structured coordinates are strong priors, despite omission of explicit phase markers.

### Controls, gates and reporting

All five controls update on the same calls with no access to evaluator state. Blind predicts 0. Exact memorizes taught triples with overwrite and returns 0 on unknown. Family stores the fifteen anchors per task, returning 0 if unknown, and reconstructs an unseen value as the sum of the row and column anchors minus the common origin modulo eight. Frozen implements the same rule but rewrites the prior value on repeated writes. Family and frozen use identical memory layouts, one write per feedback, and identical prediction rules. Their treatment of revised feedback alone differs. Other arms match exposure rather than compute. Bounded implements the family with a 32-task direct-mapped cache indexed by key modulo 32, evicting on writes to a different key. Reads never allocate. Report explicit auxiliary state, no claim of learned or internal storage for these controls. Require family perfect on pre, old-anchor recall and all post probes. Require frozen stale on every changed affected far query. Require exact perfect on direct repeats and identical unseen answers in both arms. Report any failure, never replace outcomes.

Primary estimate per size is family minus frozen **change versus sham difference in differences** in accuracy on affected far combinations. Also report raw accuracy and old value intrusions on unseen affected probes, direct retention on the same anchor, collateral accuracy, direct forgetting conditional on near correctness (null if no eligible events), and event lags counted by intervening predictions. Near and far involve different unseen combinations, so avoid treating their difference as exact item forgetting. Report initial teaching predictions separately from revision and retrieval. Uninformed reference accuracy 1/8. Bootstrap whole paired worlds 5,000 times using default_rng([851032,N]) integers(20,size=(5000,20)) and central percentile intervals for raw stage accuracies and the primary contrast. No clipping, selection or multiple-comparison claims. Include per-world counts, stream and reply digests, payload bytes excluding Python overhead, one-run elapsed time and unmetered energy. No powered efficiency comparison.

Expose a trusted Python factory for prediction, feedback and memory declaration, with separate unavailable status. Validate small off-panel cases and independently reconstruct schedules, causal ordering and control predictions. One single-thread CPU panel after source lock, 120 s timeout. No fresh participants, external data or tuning.

## Reproduction and trusted participants

Install this development revision into a local environment. Use one numerical thread and a new output path.

```sh
python -I -B -m bioneuron_bench.continual_edit local-results.json
```

The command runs the five reference procedures. The Python API also accepts a participant factory taking the fixed seed and returning an object with `predict(x)`, `learn(x, label)` and `payload_bytes()`. The current x is a tuple of three built-in integers (opaque key, row, column). Predict one integer in 0…7. Learning receives only released labels, after the prediction. Report a nonnegative built-in integer byte count after each event. This is a declaration. A factory may raise `bioneuron_bench.api.Unsupported` to decline before testing. Invalid answers or malformed byte counts fail the run.

```python
from bioneuron_bench.continual_edit import evaluate, Reference

def factory(seed):
    return Reference("bounded")  # replace with a trusted participant

for changed in (True, False):
    record = evaluate(factory, 100, 0, changed)
    print(record["status"], record["hits"])
```

Run only inspected local code. The trusted participant gets no schedule iterator or generator object, but is in the evaluator process. Seed isolation, lack of concealed memory and honest resource usage cannot be enforced here.

### Reading the record

The [aggregate receipt](extreme-demo/continual-edit.json) retains every world. Hit counts divide by N except the initial training phase, which divides by 15N. A stage interval is an array of mean, lower and upper endpoints. The lag triple is minimum, sum and maximum intervening prediction count from revision to the far direct probe. The stream digest uses little-endian uint32 key followed by uint8 row and column. The release digest uses one uint8 per event with 255 for withheld feedback. The unseen digest covers answers where both coordinates are nonzero. A byte encodes each predicted class.

Memory numbers are a compact logical payload estimate. A family record consists of a four-byte key and 15 one-byte values, including the empty marker 255. The capped table reserves all 32 records. The exact dictionary charges four bytes for the key plus one byte each for row, column and value. Python object headers, dictionary allocation, fixed code and evaluator storage are outside this estimate. The evaluator retains a task set for duplicate rejection and a delayed probe schedule. Only the model interface is strictly incremental.

## Outcome

**Correcting a stored item and applying its revision to another query separated sharply.** At 1,000 tasks the exact dictionary answered all 20,000 delayed direct probes correctly. It got 2,446 of the 20,000 unseen affected probes right (12.23%, chance 12.50%). Its unseen predictions were identical to the blind control. The dictionary's memory budget was sufficient for every taught key. Its decision rule had no way to propagate corrections beyond those keys.

| Tasks | Changed far probes | Exact or blind | 32-slot family, far affected (95% interval) | 32-slot family, far collateral | Direct initially correct then wrong | Mean direct lag |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 200 | 12.50% | 86.50% [83.50, 89.50] | 86.00% | 28/200 | 112.0 |
| 100 | 2,000 | 12.25% | 38.90% [37.75, 40.15] | 38.95% | 1,212/2,000 | 1,192.0 |
| 1,000 | 20,000 | 12.23% | 15.085% [14.68, 15.52] | 15.485% | 16,918/20,000 | 11,992.0 |

The bounded model scored 100% on immediate affected combinations at every size. It reserved 608 payload bytes. Collisions overwrite entire tasks. Even after eviction, a default zero can be correct. The long delays and competing writes increase together, so the decline cannot be attributed to elapsed time alone. The uncapped family used 19,000 payload bytes for 1,000 tasks and the exact dictionary 105,000.

The constructive family scored 100% on the unseen affected far probes in both arms. Frozen did so after sham updates, yet always answered with the earlier value after changes. Both preserved every collateral answer. The primary contrast was +1.00 [1.00, 1.00] at all sizes. The degenerate interval follows from the algebra and matched controls. It validates the evaluation design and offers no empirical evidence that a generic learner discovers the rule. In the initial teaching phase at 1,000 tasks every control was near chance at 12.49%.

One CPU panel made 5,328,000 predictions and 3,552,000 feedback calls in 16.97 s, including generation and bootstrap, excluding interpreter startup and output encoding. The arms share task worlds and labels, so these counts are work totals. The independent unit for intervals is the world. Energy was unavailable.

Protocol `ed41d54815c6d54923976d9c81ad483ef1a887bb`, source `614bfa03ee1fba409dddde3e03f51ead1cf57a79`, original receipt SHA-256 `84abce6ed53862e742db4fcc69bd41248bca27c141299c6ae4c3438f1f41fa0a`.

Run [the independent check](../audit/continual.py) with `python -I -B audit/continual.py`. It derives replies from the matrix entries and the last writer at each cache address. It verifies all stream, teacher and answer hashes, conditional forgetting counts and intervals without importing the evaluated policies.

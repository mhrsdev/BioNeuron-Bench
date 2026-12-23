# KAR | Knowledge Acquisition and Retention

Public research draft 0.1. This is a separate 0–1000 index. It never modifies the four [core scales](SCORING.md). Public seeds are for reproduction. A future independent judge must draw and commit new worlds after the participants approve the protocol. There is no public path to an official result.

## Preregistered fixture

Run five paired worlds, NumPy PCG64 seeds 4801–4805. Reset each model once per world with separate seeds 9101–9105. Train a growing prefix at 100, 1,000, 10,000, 100,000 and 1,000,000 distinct binary facts. These are nested measurements of one learner. Stages share early facts and are dependent. An explicitly shortened prefix is a development exercise. Draw distinct keys without replacement from 27-bit space. Expand each to a pair of 14-bit attributes by appending a low zero bit. Keys have no ordinal semantics. Draw independent fair bits after generating the keys. Every query is binary, chance 1/2. Correctness is exact, higher is better. Pair schedules across adapters. Use an independent query RNG and fresh operands by stage. There are no language prompts, recorded data or pretrained representations.

The stage clock counts distinct base facts. Train the first 30 facts once before exposing the remainder at the first stage. Retain facts 0–9 for delayed recall, 10–19 for near-neighbor interference and 20–29 for announced authoritative corrections. No rehearsal of the old facts. Expose ten close distractors exactly once after each stage with the H keys' lowest bit changed and an additional distinct even offset per stage, enforcing disjointness from every other key. Independently draw their labels. Replace each G bit with a fresh random value at each stage. A replacement overwrites the earlier value. Track distinct keys, extra presentations, replacements and queries separately. The learner receives only the active key and authorized feedback. It cannot consult a label array, source position or generator seed.

## Read-only examinations

For each stage probe every base fact A, B and J. Measure A before any updates to that stage on a cloned state, then on a fresh clone after its base presentations. The before-state probe over the new increment estimates pre-existing knowledge. Report prequential correctness on the increment before each labeled update. Probe C–F on 64 fresh examples per difficulty. Evaluate G–I on ten fixed keys each. Sample distinct operands uniformly from indices 30 through N−1. Never present relational answers in training. Use three reasoning depths d=2,3,4.

| Test | Target | Control |
|---|---|---|
| A Recall | Current bit for the exact attribute pair | Independent cold answers on new keys before the stage |
| B Recognition | Same meaning in swapped, bit-complemented attributes | Invert a documented bijection in the adapter. No learned synonym inference is implied |
| C Composition | XOR of d distinct facts | Single operands and individual symbols are insufficient in expectation |
| D Intervention | Use d independent facts, with a the parity of the first d−1, b the last. Confounder U is fair. X=U in observations. Y=b XOR U XOR (a AND X). Intervene with do(X=1−U) | Report observational substitution using true facts separately. It disagrees iff a=1 |
| E Contradiction | Does the XOR of d facts conflict with an independent fair proposed bit? | A constant answer has expected accuracy 1/2 |
| F Generalization | Evaluate a novel polynomial over binary inputs. The first fact is its intercept, each remaining fact gates one fresh argument via AND. XOR all terms. Sample nonzero argument patterns | Only coefficient facts were taught. Report the known grammar as a prior |
| G Update | Recall the new current bits immediately after replacement | Stale-answer rate on changed keys and accuracy on unchanged keys |
| H Interference | Same ten keys before and after the ten nearby writes | Report paired loss in percentage points |
| I Delay | Recall the earliest ten keys after all stage writes | Compare with immediate post-30 recall and elapsed training time |
| J Restart | Persist the current state, destroy the instance, restore in a fresh Python process, retest A | Require exact byte and prediction parity with the live instance. This is process-level persistence, no power-cycle claim |

## Registered scoring

For accuracy p use q(p)=max(0,2p−1). Collapse C–F over their equally sized depth groups before q. Scores are independent of hardware. N counts base facts. Let z denote accuracy on the new unique increment after base teaching and b its pre-stage baseline. Let P count all learning presentations to date. Let L be the estimated above-chance number of recalled base facts after the full stage, L=N q(J). Let R be total distinct keys including the near writes. Use the following per-stage terms and weights.

| Component | Points | Unit-interval term |
|---|---:|---|
| Acquisition | 150 | clip((z−b) / max(1−b,1/N),0,1) |
| Recall | 150 | mean of q(A) and q(B) |
| Long retention | 150 | mean of q(H), q(I) and q(J) |
| Composition | 150 | mean of q(C), q(D) and q(E) |
| Generalization | 100 | q(F) |
| Adaptability | 100 | q(G) |
| Learning efficiency | 100 | q(z) R/P |
| Capacity | 100 | L/N |

Add the eight weighted terms. Use the unweighted mean of five stages within each world, then of five worlds. Report seed values, sample standard deviation and a central 95% interval using 10,000 whole-world bootstrap samples, NumPy default_rng seed 271828. A paired comparison resamples matching world differences. No tie-break or global ranking. Measured seconds, RSS, logical payload, growth, energy and operations remain separate from presentation efficiency. Report unavailable quantities as null. These anchors reuse correlated measurements. L is an estimate under symmetric guessing and clipping gives small samples a positive bias. Always report raw accuracy.

A response must contain a single committed bit on time. No partial credit. Explicit abstention is wrong. Missing, extra, malformed or late output fails a run. An incomplete schedule, failed restore or unverified mode prevents a complete score. There is no official scoring here. As an arithmetic example, under otherwise perfect performance with b=.5, z=1, P=120 and R=110, the weighted sum is 991.667. A learner at chance gets zero if every accuracy is exactly .5.

## Reference conditions

Use a fixed binary associative response bank with hardwired address wiring and one-bit, teacher-gated overwrites. Count the full persistent signed byte per unit. Slot = (lower attribute XOR (3 × upper attribute)) modulo capacity. The prior for unoccupied slots is zero. Prefix probing and online writes follow the same chronological order. Distinct capacities 1, 1,024 and 32,768 compare a one-state control against small and larger fixed banks. These are local, supervised, gradient-free state machines with strong inductive bias. They cannot establish the capacity of a biological neuron or a conventional deep network. A frozen zero-output memory and a large bank with shuffled teaching bits serve as controls. A separately classified exact external key-value store provides a ceiling. Every adapter uses the same declared fixed grammar to derive relational predictions from retrieved bits. The grammar is supplied, so success tests use of learned factual arguments and cannot establish autonomous causal discovery. No other memory, training or feature search.

Use the same full capacity schedule for all six references and cap the longest stage at one million facts. Report any failures. A warm computational budget of 15 minutes per full public panel is a stop condition. Use one CPU process at a time apart from the restart check. No official unsupervised, reward or biological learners are tested here. Those modes require separate eligibility and feedback contracts. No inference about hidden adjudication or general intelligence follows.

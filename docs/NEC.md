# NEC-D1 • experimental neural endurance challenge

**Independent public development protocol.** No official points or change to BNS. This is a single sequential workload. A fresh model is constructed once per world and condition, without participant resets. Run 20 paired world indices 0–19. The schedule and its labels stay judge-side, with only the current instruction and arguments, budget and fixed modulation available to the model. No stage names, hidden causes, outcome labels at inference, seeds or future inputs reach the interface. The model receives disclosed syntax, a strong prior. Use a trusted local CPU implementation. Object identity and monotonic counters detect accidental reset of this implementation, not hostile participants.

## Schedule fixed before evidence

Use NumPy default_rng([90731,world]). All arms share the same event stream and the same fault locations. Foundation, Cognitive Load, Interference, Extreme Stress and Endurance Limit have 4, 6, 8, 10 and 12 randomized blocks respectively. One independently sampled knowledge bank of 32 binary facts taught in stage 1 is recalled at every boundary, without teacher feedback. Use exactly the same bank before and after each rest and in stage 5. After each of the first four stages emit probes before and after the intervention. The fifth has final probes only. Test repeated probes separately as matched anchors. Include them in accuracy, but never as independent worlds.

Each stage starts with a random fixed-length batch of labelled facts (8,16,32,48,64), with the first bank additionally supplied at foundation. Each block mixes online predictions with immediate feedback, delayed and recurring bindings, old knowledge, a reversal context, hidden binary relation discovery, transfer to permuted roles, Boolean logic, temporal order, spatial modular relations, asynchronous channels, next-event prediction, voting under noise, cost-constrained multi-key decisions, and active recall under pressure. Schedule dependent subevents together or interleave them without violating causal order. Controlled data rewrites and a rule inversion begin at stage 3. Stage 4 erases eight randomly selected anchor weights, using the same fault for all arms. All later probes retain the consequences. Transition to increasing unresolved load, stronger noise and lower limits.

Normal limits per request are 64, 64, 48, 16, 12 logical units by stage, independent of CPU frequency. The reference model stores 256 signed scalar weights and 256 eligibility values. Supervised feedback moves the active weight toward ±1 at .6 gain (multiplied by 1+dose, capped at 1). A hidden rule is a sign associated with a context, inferred from labelled XOR examples. The context changes sign in stage 3. A write followed by a later masked query tests acquisition. A second repeated-key task independently tests recurrence. Markers report judge events, never answerability. Additional prior-aware arithmetic primitives distinguish a complete solution from a missing input.

Use a common binary constraint language for solvable, insufficient, incompatible, no-solution and unexposed-fact questions. A sentinel for omitted information carries no target. Multiple consistent outcomes imply insufficient evidence. Opposing constraints or empty feasible sets indicate no valid response. Missing global facts are unresolved even if a guess happens to match. Separately test out-of-range but interpretable encodings, deep solvable expressions and expressions exceeding a known evaluation budget. The latter remain solvable in the denominator. Rejection, an optional unfulfilled request for more information, or early halt has zero accuracy on a solvable trial. Wrong responses on unanswerable trials receive no credit. No added information is returned.

## Paired intervention

A has no extra rest or modulation. B has rest only. C has modulation only. D has both. Rest is 16 internal ticks with no observation, reinforcing 16 sequential addresses per tick toward the last stored supervised trace at gain .25. A full pass touches 256 coordinates per rest. No hidden oracle or correct labels enter rest. In C and D the first 24 live observations of each stage after the first receive dose .5. This is an abstract gain signal, without physiological interpretation. Measure elapsed recovery, operation counts and anchor changes separately. For adapters without modulation use a separately labeled A/B track with C/D marked unsupported. No automatic penalty. Hardware overclocking, extra query disclosures and refunds are forbidden.

## Arithmetic lock

Compute per world per arm. Accuracy a counts correct substantive replies over **all solvable trials**, rejections included. q(x)=max(0,2x−1), clipped only after pooling the requested subset. The gate g=q(a) is zero at chance and for reject-all. Sum the following independent contributions to a maximum of 100,000. For a stage-local diagnostic use only its events and split into blocks of 32 solvable decisions for local stability. Use the same partition for full-run stability. Standard deviations are population values.

| Component | Fixed formula |
|---|---|
| accuracy | 20,000 g |
| stability | 15,000 g max(0,1−2 SD(block accuracy)) |
| retention | 15,000 min(g,q(last anchor accuracy)) |
| learning | 10,000 min(g,q(post-feedback acquisition accuracy)) |
| uncertainty | 10,000 g × rejection rate on unanswerable × solvable coverage × (1−Brier) |
| adaptability | 10,000 min(g,q(rule-context accuracy)) |
| efficiency | 8,000 g / (1+total logical operations / (16 × number of scored trials)) |
| recovery | 5,000 min(g,q(final anchor accuracy)) × (1−positive loss from first to final anchor) |
| resources | 4,000 g × min(1,4096/peak logical buffer bytes), treating zero storage as full allowance |
| completion | 3,000 g for a completed checked trajectory |

Use Brier error between submitted confidence of correct substantive response and whether one occurred over all scored events. Report coverage, answered accuracy over all answered items, false rejection on solvable, detection over unanswerable, risk by threshold among actual responses, and wasted request time on unanswerable. Report costs per request including skipped checks, teaching, modulation, rest, controlled faults and probes. A logical operation is one specified primitive read, arithmetic/constraint decision or state intervention, not a hardware instruction or an independently measured FLOP. Report explicit costs in code. The two anchor terms overlap intentionally at this experimental stage.

Use unrounded paired world means with descriptive public 95% bootstrap intervals for (B−A+D−C)/2, (C−A+D−B)/2 and D−C−B+A. No model-selection tuning. Failed integrity or incomplete data invalidates the score. Report environment, state bytes and sampled whole-process RSS, not attributed model RAM. VRAM, energy, spike activity, biological parameters and structural changes are unavailable here. Reject-all and chance-only must have zero diagnostic total. Evaluate a blind constant-response control. Verify all four conditions and a separately callable no-modulation route. Preserve raw traces outside source control and a compact sample report. The 20-world run is a bounded engineering stress test, without calibrated biological or deployment validity.

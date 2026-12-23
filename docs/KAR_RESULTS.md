# Public KAR reference panel

[Protocol e6e29f3](KAR.md) · [Source 4f2c1ee](https://github.com/mhrsdev/BioNeuron-Bench/commit/4f2c1ee) · [Offline charts](kar-example/index.html) · [Stage measurements](kar-example/runs.jsonl) · [Means and seed values](kar-example/summary.json) · [Chart coordinates](kar-example/series.csv)

Run `python -B -m bioneuron_bench.kar --out kar-panel`. The example contains 150 stages with fresh Python processes for persistence verification. All stages completed. The full run took 99.61 seconds. Another workload overlapped part of this run. Clock and memory data are diagnostic, hardware-dependent and unscored. The energy panel records an unavailable meter.

| Condition | New facts before teaching | Draft KAR (95% interval) | A at 100 | 1k | 10k | 100k | 1M |
|---|---:|---:|---:|---:|---:|---:|---:|
| Frozen | 49.61% | 37.58 (20.02–55.90) | 48.20% | 49.42% | 50.12% | 50.08% | 50.00% |
| Shuffled | 49.57% | 44.98 (25.97–67.43) | 47.20% | 49.34% | 49.95% | 50.07% | 50.00% |
| One state | 49.61% | 41.59 (25.21–54.91) | 49.00% | 50.06% | 50.39% | 49.84% | 50.00% |
| 1,024 states | 49.78% | 392.22 (384.99–399.46) | 98.40% | 82.64% | 54.92% | 50.32% | 50.06% |
| 32,768 states | 49.58% | 648.27 (645.60–651.12) | 100% | 99.32% | 92.40% | 65.22% | 51.65% |
| External dictionary | 49.61% | 997.88 (997.88–997.88) | 100% | 100% | 100% | 100% | 100% |

Uniform chance is 50%. Columns show equal-weight world means. The first accuracy averages new-increment accuracy over all stages. The exact dictionary recovers every taught target. It pays a presentation-efficiency cost. A finite bank overwrites collisions, so its accuracy approaches chance with enough competing facts. Each index includes early easy stages. It cannot summarize capacity at the largest load on its own.

**Interpretation limits**

- All references receive a fixed circuit for symbol recoding and relational reasoning. A–J test retrieval and use of factual operands within this grammar. They do not establish grammar induction or independent discovery of a causal graph.
- Base keys are even, designated interference keys are odd. This public shortcut can identify distractors. It does not encode their answer bits. The supplied learners apply the same overwrite rule to both. A hidden test should balance attribute marginals across roles.
- Predictable development seeds, including an offset relationship between data and initialization seeds, are unsafe for adjudication. Public participants can reproduce these worlds. A future independent judge must sample unrelated model and world seeds.
- Fraction correct counts guesses. The chance-adjusted estimate L also has finite-sample bias. Small H and I groups display high variance. Clipping can give points at chance. The frozen and shuffled controls show this directly. No nonzero threshold alone establishes learning.
- State bytes count serialized contents. Process RSS includes the generator and other overhead. The explicit external dictionary and all address-indexed state must be disclosed as such. No score establishes innate single-neuron capacity.
- These are supervised and control conditions. No reward-driven or unsupervised comparator enters this panel. A new mode requires its own presentation and feedback budget.

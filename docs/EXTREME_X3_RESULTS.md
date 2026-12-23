# X3 | Preserve the failed screen, separate the correction

[Original screen](EXTREME_SHORTCUT.md) · [X1a rows](extreme-demo/shortcut.json) · [X3 protocol](EXTREME_X3.md) · [X3 counts](extreme-demo/x3.json)

A class lookup on X1a's input value alone achieved 33.02% across levels, versus 26.04% for the constant competitor. Coordinates 2, 4 and 5 are replicas. All three breached the 50% single-level review threshold. At depth one, levels 1 and 2 scored 56.25% and 54.38%. Enumerate the four single-step permutation matrices, average them to obtain P, raise P to the specified depth and take the mean of its row maxima for uniform inputs. The expected best value-only accuracy is 56.25%, 42.19%, 30.76%, 25.89%, 25.02% and 25.00002% at depths 1, 2, 4, 8, 16 and 32. Other X1a tracks stayed below the practical warning thresholds.

The [corrected stream](../bioneuron_bench/balanced_programs.py) passed its own checks on 60 cells and 5,760 decisions. Every individual coordinate and both templates gave exactly 25%, including input class and operation IDs. Constant zero scored 25%. All 5,760 structured predictions and inverse checks succeeded. All 60,480 single-position interventions changed the result. There were 1,224 unique programs, including the 24 depth-one possibilities reused across worlds. Independent matrix reconstruction matched every label and input receipt.

Exact crossing of four inputs and four output rotations gives the balance guarantee for these single fields. It cannot rule out combinations, memorization of program semantics, timing or frequency exploitation in another protocol. Do not combine X3 with X1a scores. Replay to a new file with `python -B -m bioneuron_bench.balanced_programs x3-new.json`.

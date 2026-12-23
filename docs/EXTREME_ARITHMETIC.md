# X1a arithmetic interface

[Original definitions](EXTREME_BNS.md) · [Correction](EXTREME_BNS_UPDATE.md) · [Calculator](../bioneuron_bench/extreme_bns.py) · [Formatting](../bioneuron_bench/extreme_arithmetic.py)

Use `calculate(scope, rows, review)` for candidate arithmetic only. The separate external evaluator owns review, indexed by (domain, test, level, replicate), with exact independently checked row dictionaries as values. It fixes the class count, prior distribution, run and software identity, recordings, costs, actual scale, training policy and all evidence before examining participant outcomes. **Never populate review from a submitted report.** A caller who supplies their own manifest can simulate any inputs. This public interface authenticates nobody.

A row has exactly domain, test, level, replicate, scope, status, digest, raw and value. Each of 1,320 rows needs a unique SHA-256 receipt in lowercase hex including cell identity. Canonical JSON row equality, input types, domains, dimensions and derived value are checked. Scope requires model, hardware, precision, policy, track and revision X1a. Level 1–12 and replicate 0–4 are integers. Only tested rows pass. Unavailable or incomplete evidence keeps the candidate null. Official BNS and eligibility remain unavailable in all cases.

| Domain | Raw row fields |
|---|---|
| cognitive | accuracy and classes. Replace accuracy with direct and recall for grand. Add tasks for continual. |
| biological | rmse_mv for voltage. Integer tp, fp and fn for events. |
| efficiency | accuracy, classes, ms, bytes, operations and mj |
| scalability | accuracy, classes, base_rate, rate, base_bytes, bytes, base_size and size |
| knowledge | accuracy, classes and facts |

Rates and accuracy are fractions. Scaling rates are measured examples per second. Bytes and operation counts must be positive integers. For efficiency use synchronized elapsed time and energy per scheduled operation in the declared profile. Inputs such as audio accuracy require separate verification of the entire underlying prefix and modality profile. Agreement of scalar fields is insufficient to verify how data were collected.


```python
from bioneuron_bench.extreme_bns import calculate
from bioneuron_bench.extreme_arithmetic import export_arithmetic

result = calculate(scope, rows, independent_review)
export_arithmetic(result, "arithmetic-local")
```

The JSON contains the five domain values on 0–1 and 0–1000 scales, test-level signed means, individual world values and paired bootstrap intervals. Whole replicate groups are resampled jointly across tests and domains 10,000 times with NumPy seed 271828. Signed effects enter the mean before clipping. The bootstrap recomputes the nonlinear score for each resample. This assumes a meaningful pairing of replicate groups and five independent groups. The CSV keeps the 264 test-level means. HTML and Markdown summarize the result including the official-status warning. The generated synthetic fixture exercises all four formats and checks a case with efficiency 500 and each other domain 1000, giving candidate arithmetic 87,055.06. It conveys no benchmark result. Reproduce with `python -B -m unittest discover -s tests -p "test_extreme_export.py"`.

# Where the proposed floor changes the ranking

**Synthetic arithmetic study S1. No participant results or official points.** We recommend withholding ratification of the 13-category cap. It turns every profile with one measured zero into the same score, and frequently ignores genuine changes to a nonlimiting capability. Preserve the signed category measures, uncapped arithmetic and weakest component side by side. Any change of rule requires independent validation.

See the [D1 protocol](BNS13_PROTOCOL.md), [paired plan](BNS13_SENSITIVITY.md), [frozen calculation](../bioneuron_bench/bns13_sensitivity.py) at ed8d446c, and [full numerical results](bns13/stress.json). Reproduce into a fresh file with `python -m bioneuron_bench.bns13_sensitivity --out stress.json`.

## Paired comparison

Each block uses the same 5,000 hypothetical profiles for all four methods. “Zero pairs” counts the percentage of all 12,497,500 unordered pairs tied at zero. “Unchanged” is the percentage of actual single-category changes by −.02 or +.02 that left the score unchanged. “Detected” counts profiles where adding .10 to the strongest category increased the score. Columns after the mean are percentages.

| Profile | Method | Mean / 100,000 | Zero | Zero pairs | Unchanged − | Unchanged + | Detected |
|---|---|---:|---:|---:|---:|---:|---:|
| interior | additive | 49997.58 | 0.00 | 0.00 | 0.00 | 0.00 | 100.00 |
| interior | category | 46239.14 | 0.00 | 0.00 | 55.00 | 57.26 | 37.88 |
| interior | domain | 48993.83 | 0.00 | 0.00 | 17.48 | 17.86 | 80.46 |
| interior | earlier | 47870.82 | 0.00 | 0.00 | 6.56 | 6.74 | 92.52 |
| single zero | additive | 46163.63 | 0.00 | 0.00 | 0.00 | 0.00 | 100.00 |
| single zero | category | 0.00 | 100.00 | 100.00 | 100.00 | 92.26 | 0.00 |
| single zero | domain | 34144.47 | 23.84 | 5.68 | 36.53 | 34.56 | 61.68 |
| single zero | earlier | 34427.48 | 23.84 | 5.68 | 31.50 | 29.38 | 67.56 |
| sparse | additive | 39995.30 | 0.00 | 0.00 | 0.00 | 0.00 | 100.00 |
| sparse | category | 2679.17 | 94.26 | 88.85 | 96.60 | 96.04 | 2.12 |
| sparse | domain | 20652.99 | 49.96 | 24.96 | 55.58 | 54.94 | 40.76 |
| sparse | earlier | 21406.94 | 49.96 | 24.96 | 53.74 | 53.32 | 42.30 |

“Category” is D1, “domain” caps the same sum at twice the weakest grouped domain times 100,000, and “earlier” applies the previous geometric envelope to those same five synthetic inputs. No historical scores were converted. Across interior profiles the category rule had median absolute change zero for a +.02 perturbation. Its 95th percentile for that change reached 4,000 points in the single-zero stratum because improving the sole bottleneck releases the cap. This is a discontinuity in sensitivity to *which* component changes. The cap itself is continuous.

## Worked cases

When every category equals .5, all four methods yield 50,000. With every other category at 1, reducing robustness to .10 gives an additive 95,500 but caps D1 at 20,000. At zero robustness the grouped cap still allows 95,000 while D1 yields zero. At zero knowledge the 88,000 additive points collapse to zero under all three constrained formulas. See the [exact cases](bns13/sample/sensitivity.json). A numerical zero is a measurement here. Absent evidence is ineligible for a candidate and is never imputed as zero.

These strata deliberately probe extremes. Their frequencies are design choices and cannot estimate the prevalence of real entrants with weak abilities. A domain cap can hide a failed subcategory. Additive scoring always detects these strongest-category improvements but permits compensation. Before selecting a rule, define which abilities are indispensable, check measurement error near zero and test ranking stability on independent, prospectively registered evidence. We retained all existing coefficients and rules.

The [guide](BNS13_GUIDE.md) covers the [reference manifest](bns13/reference.json) and example exports as [JSON](bns13/sample/result.json), [CSV](bns13/sample/result.csv), [Markdown](bns13/sample/result.md) and [HTML](bns13/sample/index.html).

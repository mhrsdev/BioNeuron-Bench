# Report Studio D1

Studio turns a local run or a set of declared measurements into a shareable report. It issues **no official scores**. Run these commands from a checkout in an isolated environment with the package installed. Graphics require the optional Matplotlib dependency and run without a display server.

```sh
python -m pip install matplotlib==3.10.8
python -m bioneuron_bench.studio --manual Trial 1 0.71 --out first
python -m bioneuron_bench.studio --input docs/studio-example.csv --out comparison
```

Open `index.html` or print `report.pdf`. The first page is also available as `summary.png` and `summary.svg`. Each page has both graphic formats. `report.json` carries the numerical record, `rows.csv` the heatmap cells, and `notes.txt` and `report.md` summarize provenance and limitations. Each run requires a new output directory. Discard partial output if any step returns an error.

## Choose an evidence route

| Source | CLI example | What the report establishes |
|---|---|---|
| Manual | `--manual Toy v1 0.70` | One declared fraction, no verified model or scoring evidence |
| Imported | `--input measurements.json` | Self-reported values checked for format and range |
| X1a | `--extreme run-directory` | Local experimental report with five worlds and twelve levels per track |
| BNS13 | `--bns bundle plan.json review.json` | Replay of supplied evidence and arithmetic using the shipped versioned verifier |
| NEC-D1 | `--nec run-directory` | Experimental local arm summaries and trace charts with receipt checks |

Repeat import options to compare versions or architectures, up to twelve profiles. Only compare results with matched workloads, feedback, budgets and machines. X1a can also run directly with `--run-extreme partial` in place of `--extreme run-directory`. This writes raw output under `run/` and automatically renders the report. It uses the built-in controls and accepts `none`, `partial` or `full`.

### Replay a synthetic public example

```sh
python -m bioneuron_bench.studio --bns docs/bns13/sample docs/bns13/sample/precommit.json docs/bns13/sample/review.json --out replay
```

This arithmetic fixture gives **95,000 candidate points** on the 100,000 scale. It exercises 13 categories and 444 level cells. The verifier checks the supplied bundle against the plan and review. It cannot establish the identity, independence or honesty of a reviewer or machine. A mismatch stops export. Signed levels remain signed, without reinterpretation as raw accuracy. The bundled method is experimental. Declared records cannot enter this route by setting a field. The radar shows up to thirteen categories and the heatmaps paginate the complete level matrix.

### Render the endurance experiment

```sh
python -m bioneuron_bench.nec --out local-nec
python -m bioneuron_bench.studio --nec local-nec --out endurance
```

Generate all three artifacts together. The example summary alone cannot reconstruct the trace. Studio checks both SHA-256 receipts, arm membership, ordered ticks and stages, test counts and operation totals. These checks detect mismatches between supplied files. An author could replace files and receipts together. The candidate arithmetic comes from NEC-D1 and remains separate from BNS.

The opening plot and five stage panels use the running mean of the last 32 answerable tests, carried between tests. The trace view always uses world zero, D for the four-arm run or B for the two-arm run. Marker colors distinguish stage starts, rests, modulation, rule changes and faults. Other panels show cumulative accuracy, anchor loss relative to first recall, confidence, correct rejection of unsolvable cases, weight change, process RSS, latency, operations, budget, boundary probes and paired modulation differences. Unsupported VRAM and energy stay empty. Software modulation and stage-specific work limits are interventions in a simulation. They establish neither a biological dopamine effect nor a hardware frequency response. Budgets and task mix vary together.

The final charts use all 20 worlds. Each arm’s JSON record includes stage data, paired effects and per-domain points. Peak and weakest stages use answerable accuracy. Recovery is stage five minus four, and decline is stage one minus five. Operations are totals across all worlds per arm. Panel time includes controls and logging. NEC latency quantiles pool test events, while X1a averages cell quantiles. Read [the experiment guide](NEC_GUIDE.md) before interpretation.

## Data contract

[Example CSV](studio-example.csv) contains invented values. For JSON use a list of objects with the same columns.

```json
[{"name":"Toy","version":"2","axis":"Recall","level":1,"accuracy":0.82,"neurons":3}]
```

The five fields through accuracy are mandatory. Use a string version and integer levels from 1 through 64. Accuracy, learning, retention and active_fraction are fractions. Error is one minus accuracy. Declared and X1a profiles weight each row equally. RAM and VRAM use maxima across rows. Timing fields are latency_ms (median), p95_ms and p99_ms in milliseconds. Other optional fields include ram_bytes, vram_bytes, energy_j, ops, spikes, neurons, synapses, parameters, capacity_facts and throughput in events per second. Repeated text fields architecture, hardware, overclock and limitations must agree within a profile. Leave unmeasured values empty. Labels must be printable, trimmed, up to 96 characters long and free of leading spreadsheet operators. Provide unique cells, at most 80 axes and 10,000 rows per import.

Use `--topology graph.json` only with one declared profile. Provide up to 32 distinct labels and 256 directed edges, for example `{"nodes":["input","output"],"edges":[["input","output"]]}`. The circular layout conveys declared connectivity only. Missing anatomy or activity measurements cannot be inferred.

Run `python -m unittest discover -s tests -p test_studio.py` to check input handling, arithmetic replay and export. The graphics test requires Matplotlib.

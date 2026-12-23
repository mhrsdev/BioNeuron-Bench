# BioNeuron-Bench

**Phase 0 · public draft · no official scores or ranking**

A proposal for comparing learning systems under explicit operating constraints. A raw-signal model, a feature-based spiking model and a resource-unlimited hybrid answer different questions. Choose a track before comparing results.

| Start here | Purpose |
|---|---|
| [Rules](RULES.md) | Eight tracks, prohibited practices, disputes and consequences |
| [Specification](SPECIFICATION.md) | Evaluation order, counting, uncertainty and 16 required controls |
| [Roadmap](ROADMAP.md) | What works today and what blocks an official benchmark |
| [Contributing](CONTRIBUTING.md) | Propose a task, run tests or challenge a design decision |
| [Security](SECURITY.md) | Trust boundary and private reporting |

## Current use

Read the draft and challenge its assumptions with small, public synthetic examples. This repository starts independently. No participant model, recording collection or hidden evaluation data ships with it. The development tools cannot serve as an independent judge. Public seeds are debugging aids. Treat every local result as provisional.

Run the public test suite in a clean Python environment from this directory.

```sh
python -m unittest discover -s tests -v
```

Official evaluation requires agreement from participants **and** an independent audit of the frozen protocol, scoring and execution environment. No v1 release is implied. Neither the name nor an example model establishes biological fidelity, clinical suitability or endorsement by another benchmark.

Code and original documentation use the [Apache License 2.0](LICENSE). Third-party resources remain subject to their own terms.

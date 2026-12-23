# Contributing to the draft

Start with a public issue naming the task, track, affected rule, expected outcome and a small synthetic counterexample. Declare conflicts of interest. For suspected security or hidden-data issues follow [the security policy](SECURITY.md) instead.

Contribute original, reviewable code licensed under [Apache 2.0](LICENSE). Cite sources, distinguish estimates from measurements and document rights for any dependency. Do not upload participant artifacts, data collections, credentials, evaluation keys, personal information or machine-specific paths. Tests should use generated fixtures. Avoid network calls and downloads.

Use Python 3.10 or later and a clean virtual environment. For the reference CI environment install NumPy 2.2.6 and psutil 7.0.0 on Python 3.12. Run `python -m unittest discover -s tests -v` from the repository root. Include a regression test, a failure example and any changes to disclosure, comparability or resource use. Only run code you have reviewed.

Protocol changes need a written rationale, compatibility assessment, proposed version and an independent review. Preserve historical receipts. Never silently rescore an earlier release. Rules for an official competition require participant agreement and an independent audit.

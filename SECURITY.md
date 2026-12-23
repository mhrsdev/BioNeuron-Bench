# Security and integrity

The development harness executes trusted Python code. Local subprocesses, restricted environment variables, containers, tests and hashes alone do not establish an isolation boundary. Do not run untrusted submissions or give this project credentials, sensitive data, production mounts or access to a container daemon. Public CI runs repository tests only. It must never execute participant submissions.

For a security concern use GitHub private vulnerability reporting if available. Otherwise open a minimal issue requesting a confidential contact channel, without exploit details, secrets or protected data. Include only the affected revision and a broad category publicly. In a private channel provide a redacted receipt and a minimal safe reproduction. Stop any affected evaluation and preserve evidence for independent review.

The [required controls](SPECIFICATION.md) remain prospective. See [Docker security guidance](https://docs.docker.com/engine/security/) and [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use).

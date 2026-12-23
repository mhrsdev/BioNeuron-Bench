# Development smoke container

Only a previously reviewed local image may be used. Never place a submission, dataset, secret, or credential in the build context. Build from a clean public checkout. Choose an approved public Python 3.12 slim image pinned to a complete registry digest. Install dependencies at build time. Example with the base digest supplied by your environment follows.

```sh
docker build -f docker/Dockerfile --build-arg BASE="$BASE" -t bench-smoke .
IMAGE=$(docker image inspect --format '{{.Id}}' bench-smoke)
python docker/profile.py "$IMAGE"
python docker/profile.py "$IMAGE" --execute-reviewed
```

The default command prints the profile only. The smoke entry point runs a fixed built-in replay with no host mounts, no network and a read-only root. Consult [Docker runtime options](https://docs.docker.com/engine/containers/run/) before deployment.

The [Linux CI smoke job](https://github.com/mhrsdev/BioNeuron-Bench/actions/runs/51380802893) used a reviewed pinned base and passed runtime checks on a disposable GitHub-hosted runner. It checks non-root execution, read-only root, no visible external interface, no effective capabilities, no new privileges and no standard Docker socket. The container shares its host kernel. It is unsuitable for untrusted submissions. A client timeout is not proof of process cleanup. Never attach credentials or host data. Independent isolation and cleanup supervision remain mandatory for actual judging.

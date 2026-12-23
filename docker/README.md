# Development smoke container

Only a previously reviewed local image may be used. Never place a submission, dataset, secret, or credential in the build context. Build from a clean public checkout. Choose an approved public Python 3.12 slim image pinned to a complete registry digest. Install dependencies at build time. Example with the base digest supplied by your environment follows.

```sh
docker build -f docker/Dockerfile --build-arg BASE="$BASE" -t bench-smoke .
IMAGE=$(docker image inspect --format '{{.Id}}' bench-smoke)
python docker/profile.py "$IMAGE"
python docker/profile.py "$IMAGE" --execute-reviewed
```

The default command prints the profile only. The smoke entry point runs public tests with no host mounts, no network and a read-only root. Consult [Docker runtime options](https://docs.docker.com/engine/containers/run/) before deployment.

**Not an untrusted submission runner.** The profile does not attest the image, bound logs, eliminate side channels, isolate the host kernel or guarantee container cleanup on a client timeout. A 90-second client timeout may leave a container alive. Use a disposable host with an independent lifecycle watchdog. Validate support for memory and process limits and confirm isolation on that host. The local review only tested argument construction. No sandbox certification is claimed.

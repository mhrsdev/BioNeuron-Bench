"""Development containment profile. It never takes a submission or host mount."""
import argparse
import re
import subprocess


def command(image):
    if not re.fullmatch(r'sha256:[a-f0-9]{64}', image):
        raise ValueError('require a reviewed local image ID')
    return [
        "docker", "run", "--rm", "--pull=never", "--network=none", "--read-only",
        "--cap-drop=ALL", "--security-opt=no-new-privileges", "--user=65532:65532",
        "--pids-limit=32", "--memory=768m", "--memory-swap=768m", "--cpus=1",
        "--ulimit=nofile=128:128", "--tmpfs=/tmp:rw,noexec,nosuid,nodev,size=32m",
        "--stop-timeout=3", "--env=OPENBLAS_NUM_THREADS=1", image,
    ]


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('image')
    parser.add_argument('--execute-reviewed', action='store_true')
    opts = parser.parse_args()
    args = command(opts.image)
    if opts.execute_reviewed:
        subprocess.run(args, timeout=90, stdin=subprocess.DEVNULL, check=True)
    else:
        print(' '.join(args))

# Installation

Use a clean checkout of an agreed revision. The alpha targets Python 3.10 or newer and tests Python 3.12. No accelerator or external datasets are required. Install only reviewed code.

```sh
git clone --branch v0.2.0-alpha.1 --depth 1 https://github.com/mhrsdev/BioNeuron-Bench.git
cd BioNeuron-Bench
```

## Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
$env:OPENBLAS_NUM_THREADS = "1"
$env:OMP_NUM_THREADS = "1"
python -m pip install numpy==2.2.6 psutil==7.0.0 jsonschema==4.25.1
python -m pip install .
```

If activation is unavailable, use `.\.venv\Scripts\python.exe` and `.\.venv\Scripts\bioneuron-bench.exe` directly. Do not loosen machine-wide policies.

## Linux shell

```sh
python3.12 -m venv .venv
. .venv/bin/activate
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m pip install numpy==2.2.6 psutil==7.0.0 jsonschema==4.25.1
python -m pip install .
```

## Check installation

```sh
python -m pip check
python -m unittest discover -s tests -v
bioneuron-bench list
```

Reinstall after switching revisions. On Windows the symlink-creation test may skip under standard permissions. Linux CI covers that path. Follow the [quickstart](QUICKSTART.md).

## Accelerator use

No built-in GPU path exists. A custom adapter may implement device placement and synchronize(). Maintain input order. The runner cannot validate accelerator timing, VRAM or energy without independent instrumentation. Leave unavailable fields blank and never mix CPU and GPU cost rankings.

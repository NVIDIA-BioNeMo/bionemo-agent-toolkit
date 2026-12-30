# Recover a cuEquivariance PyTorch CPU environment

Use this guide for a cuEquivariance PyTorch import failure or an explicitly
requested isolated CPU environment. Skip setup when the project imports work.
Only run the probe when local execution is authorized. It loads package code
and prints private paths. Redact paths before sharing.

```python
import importlib
import sys

print("python:", sys.executable, sys.version.split()[0])
available, import_errors = {}, {}
for name in ("torch", "cuequivariance", "cuequivariance_torch"):
    try:
        module = importlib.import_module(name)
        available[name] = module
        print(name, getattr(module, "__version__", "unknown"), module.__file__)
    except (ImportError, OSError) as error:
        import_errors[name] = f"{type(error).__name__}: {error}"
        print(name, import_errors[name])
```

- Reuse working imports. If only cuEquivariance is missing, propose adding compatible `cuequivariance-torch` while retaining PyTorch.
- If PyTorch is missing, verify the project interpreter. Report inaccessible installations separately from new environments.
- For binary mismatches check the reported package, path and compatibility.

## Optional isolated installation

Explain the commands and obtain explicit approval before creating a venv or installing. The example writes a temporary environment and allows pip to download and execute third-party code. Allow space for pip's cache. Use an unprivileged account, approved sources and the project's lockfile when available.

For isolation, run from this skill's directory with pip 22.3+. Review the hashes in `scripts/torch-cpu-wheels.txt` and the pins in `scripts/requirements.txt` before proceeding.

```bash
set -eu
cueq_python=$(python3 -c 'import sys; print(sys.executable)')  # Use the selected Python here.
cueq_env=$(mktemp -d "${TMPDIR:-/tmp}/cueq-cpu.XXXXXX")
"$cueq_python" -m venv --without-pip "$cueq_env"
"$cueq_python" -m pip --python "$cueq_env" install --cert "${PIP_CERT:-/etc/ssl/certs/ca-certificates.crt}" -q --no-deps -r scripts/torch-cpu-wheels.txt
"$cueq_python" -m pip --python "$cueq_env" install --cert "${PIP_CERT:-/etc/ssl/certs/ca-certificates.crt}" -q -r scripts/requirements.txt
cueq_python="$cueq_env/bin/python"
"$cueq_python" -c 'import sys, torch, cuequivariance_torch; assert torch.version.cuda is None; print("CPU setup complete:", sys.executable, torch.__version__, cuequivariance_torch.__version__)'
```

On other platforms follow project setup. Without pip use installed `uv`. Keep TLS verification and the system or approved [PIP_CERT](https://pip.pypa.io/en/stable/topics/https-certificates/) bundle. After a failed download use a configured CPU mirror/cache or report the blocker. Keep CPU wheels.

After setup, run the complete requested example using the selected
`cueq_python`. A successful package check establishes importability only.

# Environment setup on a fresh machine

Needs uv (0.11 or later) and network access to PyPI. No Docker, no credentials.

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

`uv sync --frozen` installs exactly the versions in uv.lock (cedarpy 4.12.2, numpy 2.1.3, pytest 8.3.4) under Python 3.12.

Inputs: clone https://github.com/cedar-policy/cedar-examples, check out commit 99280344d5500be00940102033053cfdaee29a86, and point STUDY016_BENCH at its oopsla2024-benchmarks folder if it is not at the default path in src/slicer.py. Check the file hashes listed in FEASIBILITY.md.

Runs, from the package root:

```
environment/.venv/bin/python scripts/run_baseline.py <new-run-name>
environment/.venv/bin/python scripts/run_extension.py <new-run-name>
```

Both refuse to reuse an existing run directory. The extension runner also refuses to start if any file covered by results/freeze.json has changed.

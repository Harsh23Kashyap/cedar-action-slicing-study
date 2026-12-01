# scripts

- run_baseline.py `<run-name>`: development-slice baseline (seeds 0 to 4); scale is fixed in the file.
- run_extension.py `<run-name>`: sealed extension run (seeds 1000 to 1009 per app); checks the seal first and writes a new run directory.
- analyze.py: per-app primary endpoint and 95% half-width from extension.json.

All three find the toolkit at `../../toolkit`, relative to the package folder (AMENDMENT-1.md).

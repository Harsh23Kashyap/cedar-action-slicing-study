# Amendment 1: relative paths in the run code

Date: 2026-12-01. Stage 5 correction, made after the audit (AUDIT.md) and the final verification found absolute laptop paths in the public release.

## What changed

Path lookups only. No method, seed, cohort, endpoint, threshold or analysis step changed.

- scripts/analyze.py line 8, scripts/run_baseline.py line 9, scripts/run_extension.py line 13 (sealed: analyze.py, run_extension.py): the toolkit import path is now computed from the file's own location (four directories up, then `toolkit`) instead of an absolute home-directory path. The layout `<root>/projects/study-016` with `<root>/toolkit` beside it, and `packages/study-016` in the batch ZIP, both resolve the same way.
- src/slicer.py line 17 (sealed): the default benchmark directory is now `<root>/cache/study-016/cedar-examples/oopsla2024-benchmarks`, computed the same way. The `STUDY016_BENCH` override is unchanged.
- validate/compare_rerun.py (not sealed): the recorded rerun command is relative and built from the run name, and an optional third argument names the output file so a second comparison does not overwrite results/rerun.json.

## What was kept

- The original sealed files and the original seal are kept byte for byte in private/amendment-1/original/ (private because they hold the home-directory path). The original seal is also kept at results/freeze-pre-amendment-1.json; its 8 hashes match those copies.
- results/runs/extension-1, results/runs/rerun-1, results/extension-validation.json, results/rerun-validation.json and results/rerun.json are first outputs and are not edited.

## New seal and checks

- results/freeze.json is a new seal (label `amendment-1`) over the same 8 files plus this file.
- A new run directory results/runs/amendment-1 is produced by the amended code under prt heavy, validated by validate/validate_extension.py (results/amendment-1-validation.json) and compared field by field with extension-1 by validate/compare_rerun.py (results/amendment-1-rerun.json, timing fields excluded).
- If the comparison does not match, the non-match is reported and extension-1 stays the result of record.

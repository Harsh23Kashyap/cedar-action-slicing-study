# validate

- validate_extension.py `<run-dir> <name>`: separate check of a run from its raw outputs (10 checks, 8 planted corruptions); writes results/`<name>`-validation.json and refuses to overwrite.
- compare_rerun.py `<orig-run> <rerun>`: exact comparison with timing fields excluded; writes results/rerun.json and refuses to overwrite.

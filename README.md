# Action-aware policy slicing on the Cedar template benchmarks

A small study built on the paper "Cedar: A New Language for Expressive, Fast, Safe, and Analyzable Authorization" (OOPSLA 2024, arXiv 2403.04651v2). It reproduces the paper's sound policy slicing check on two benchmarks and measures one extension.

## Question

On the paper's gdrive-templates and github-templates benchmarks, does adding the action scope to the slice key shrink the slice by a predictable share, with no change in any authorization decision?

## Finding

- Adding the action scope cut the slice by a mean of 0.718 on gdrive-templates (95% half-width 0.019, 10 of 10 datastores) and 0.400 on github-templates (half-width 0.018, 10 of 10 datastores), at 50 entities per type and 200 requests per datastore. The sealed target, a lower 95% bound of at least 0.30 in both apps, was met (0.700 and 0.382).
- Control: the paper's scope-only slice on the same datastores and requests. Mean slice size was 5.41 policies (scope key) against 1.52 (action key) on gdrive and 3.44 against 2.06 on github.
- Decisions matched unsliced evaluation for 4,000 of 4,000 requests under each key, 0 discordant.
- Main limit: requests come from our uniform sampler, not the paper's generator, so the size of the cut depends on that action mix. Timing is wall clock with Python overhead and is not a claim about Cedar's Rust slicer.

## What was done

- Reproduced: Fig. 15 sound slicing behaviour, on a development slice of 5 datastores per app; 4 of 4 pre-stated checks met (BASELINE_FIDELITY.md). Mode: a Python reimplementation of the slicing index, with cedarpy 4.12.2 as the evaluator.
- Extended and measured: an action-aware slice key, sealed in PROTOCOL.md before the evaluation cohort (seeds 1000 to 1009 per app) was generated.
- The website shows the result, the control and each of the 20 evaluation datastores, with a case-note export.

## How to run

From this folder, with Python 3.12 and uv:

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -B -m pytest -q tests
environment/.venv/bin/python -B validate/validate_extension.py results/runs/extension-1 <new-name>
environment/.venv/bin/python -B scripts/run_extension.py <new-run-name>
environment/.venv/bin/python -B validate/compare_rerun.py results/runs/extension-1 results/runs/<new-run-name> results/<new-run-name>-rerun.json
```

The validator and compare script refuse to overwrite existing outputs. The scripts find the toolkit at `../../toolkit` and the benchmarks under `../../cache/study-016/` (or `STUDY016_BENCH`), as set by AMENDMENT-1.md.

Site:

```
cd website && npm ci && npm run build && npm run check && npm run preview
```

## Evidence labels

Each claim in CLAIMS.md and claims.json carries one label: `actual local execution`, `separately implemented local validation`, `clean rerun` or `unrun`.

## Limits

- One entity count (50) and one connection probability (0.05).
- Per-request decisions and slice members are not stored; the validator checks agreement and kept share from per-datastore counts.
- No novelty search was done; XACML targets already index policies by action.
- The paper-scale baseline (200 datastores x 500 requests x 7 sizes) is unrun.

## Licenses and credits

Our code is MIT (LICENSE). Third-party parts and their licenses are in THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Written by Harsh Kashyap with AI assistance. Not affiliated with or endorsed by the paper's authors, Amazon Web Services or the University of Pennsylvania.

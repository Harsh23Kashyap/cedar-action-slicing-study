# Findings

## Primary result

Adding the action scope to the Cedar slice key cut the slice by a mean of 0.718 on gdrive-templates (95% half-width 0.019, lower bound 0.700, 10 of 10 datastores) and 0.400 on github-templates (half-width 0.018, lower bound 0.382, 10 of 10 datastores), at 50 entities per type with 200 requests per datastore. The sealed target was a lower bound of at least 0.30 in both apps, so the hypothesis is supported in both. Per-datastore reductions ranged from 0.674 to 0.752 (gdrive) and 0.363 to 0.444 (github). Label: actual local execution, separately implemented local validation, clean rerun.

## Control beside it

The control is the paper's scope-only slice on the same datastores and requests. Mean slice size was 5.41 policies under the scope key against 1.52 under the action key (gdrive, of a mean 492.8 policies in the store), and 3.44 against 2.06 (github, of a mean 250.6). Decisions agreed with unsliced evaluation for 2,000 of 2,000 requests per app under both keys, 4,000 of 4,000 per key across both apps, with 0 discordant.

## Mechanism check

The kept share of linked policies was 0.228 (predicted 0.2) on gdrive and 0.577 (predicted 0.6) on github, both within the sealed 0.05.

## Baseline

On a development slice (seeds 0 to 4, 1,000 requests per app) our reimplementation of the paper's slicer met all 4 pre-stated checks against Fig. 15: 1,000 of 1,000 decisions agree per app, mean slice fraction 0.010 and 0.014 at 50 entities, linked policies grow 79x and 78x from 5 to 50 entities, and unsliced time exceeds sliced time (769.5 against 111.8 µs, 422.2 against 84.2 µs). Our absolute times are higher than the paper's and include Python call overhead.

## What failed

Nothing in the sealed plan failed. 0 of 20 datastore runs failed and no amendment was needed.

## Limits

- Wall-clock timing includes Python overhead; the action key's time gain (scope 91.9 against action 65.0 µs median on gdrive, 62.6 against 59.4 µs on github) is secondary and not a claim about Cedar's Rust slicer.
- Requests come from our uniform sampler, not the paper's fuzzer-based generator, and the predicted kept share depends on that uniform action mix.
- One entity count (50) and one connection probability (0.05) only.
- Per-request decisions and slice members are not stored, so the validator checked agreement and kept share from per-datastore counts.
- The idea is not checked for novelty; XACML targets already index policies by action.

## Unrun

- Novelty search on action-indexed policy slicing: not searched at quick depth.
- The baseline at the paper's full scale (200 datastores x 500 requests x 7 sizes): not run. scripts/run_baseline.py takes only a run name and has the development scale built in, so a full-scale run needs a code change first; the current command is `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_baseline.py <run-name>`.

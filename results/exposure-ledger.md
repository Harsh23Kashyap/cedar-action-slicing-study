# Exposure ledger

What was seen before the seal, so later readers can judge which choices were made after looking at data.

| Date | Data seen | Seeds | What was looked at | Choices it informed |
|---|---|---|---|---|
| 2026-12-01 | smoke test | store seed 0, request seed 1, 50 entities, 20 requests per app | decision agreement, slice sizes for 6 requests | none beyond confirming the code runs |
| 2026-12-01 | development baseline, results/runs/baseline-dev-1 | datastore seeds 0 to 4, 5 and 50 entities, 100 requests each | agreement, slice fraction, median times, and the action-vs-scope reduction per datastore (gdrive mean 0.720, github mean 0.414 at 50 entities) | the 0.30 target and the cohort size of 10 per app (from the dev standard deviation); the retention predictions 0.2 and 0.6 were derived from the policy files and the generator, but were written after the dev reductions were seen |

The evaluation cohort (datastore seeds 1000 to 1009) has not been generated or looked at.

The development baseline ran with an earlier src/experiment.py that lacked the linked_retention_action and median_us_action_sliced fields; the fields it did record are computed by the same code as the sealed version.

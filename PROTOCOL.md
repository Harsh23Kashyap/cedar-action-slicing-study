# Protocol: action-aware slice keys for Cedar policy slicing

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `python3 -m prt seal` (results/freeze.json). The evaluation cohort has not been generated. Exposure before the seal is listed in results/exposure-ledger.md.

## Question

On the Cedar paper's gdrive-templates and github-templates benchmarks, does adding the action scope to the slice key shrink the slice by a predictable share, with no change in any authorization decision?

## Hypothesis

A linked template stays in the action-aware slice only if the request action satisfies the template's action scope. With uniform request actions and uniformly chosen templates, the kept share of linked policies is 0.2 (gdrive-templates) and 0.6 (github-templates), and the mean per-datastore slice-size reduction against the scope-only key is at least 0.30 in both apps.

## Data

- Entity stores from the authors' generators (cedar-examples commit 99280344d5500be00940102033053cfdaee29a86), 50 entities per type, connection probability 0.05, as in the paper. File hashes in FEASIBILITY.md.
- Policies and schemas: benches/gdrive-templates and benches/github-templates at the same commit.
- Requests: 200 per datastore, uniform action, then uniform principal and resource of the types the schema allows for that action; request seed = datastore seed + 7919.

## Evaluation cohort

- Rule fixed now: datastore seeds 1000 to 1009 (10 per app), 50 entities per type, 200 requests each, 4,000 requests in total.
- Development slice used before the seal: seeds 0 to 4 at 5 and 50 entities, 100 requests each. Those seeds are never part of the evaluation cohort.
- Size: the development standard deviation of the per-datastore reduction was 0.020 (gdrive) and 0.022 (github) over 5 datastores. With 10 datastores and t(9) = 2.262, the expected 95% half-width is 2.262 x 0.022 / sqrt(10) = 0.016, under the precision floor of 0.02. Eight datastores would give 0.018; 10 is chosen for margin against a larger standard deviation in the cohort.

## Methods

- Scope-only slicing: src/slicer.py Store.slice_scope, a reimplementation of slicing.rs get_slice (keys (P, ancestors of P, Any) x (R, ancestors of R, Any)).
- Action-aware slicing: Store.slice_action keeps a policy from the scope slice only if its action scope is absent, or `==` with the request action, or `in` a set that contains the request action or one of its ancestors in the schema's action hierarchy.
- Each request is evaluated with cedarpy 4.12.2 against the full policy set, the scope slice and the action slice. Each slice is parsed outside the timer.
- Runner: scripts/run_extension.py checks the seal, refuses an existing run directory, runs one subprocess per datastore with a gzip receipt, writes progress.jsonl and extension.json, then runs scripts/analyze.py.

## Control

The paper's scope-only slice on the same datastores and requests. It is the strongest equally informed control: it uses the same entity hierarchy and request, and differs only in ignoring the action scope.

## Primary endpoint

Per app, the mean over datastores of the per-datastore reduction 1 - (sum of action-slice sizes) / (sum of scope-slice sizes) at 50 entities per type. Numerical target: lower 95% bound at least 0.30 in both apps, with every decision in agreement.

## Analysis plan

- Independent unit: the datastore (one generator seed). Requests are clustered within a datastore and are not treated as independent.
- Estimate: mean of the 10 per-datastore reductions, 95% t interval with 9 degrees of freedom.
- Minimum detectable effect and sample size: at the precision floor (half-width 0.02), the design resolves a reduction of 0.30 from a tie at 0.05 with a gap of 0.25; cohort size from the development calculation above.
- Discordant-pair floor: decision agreement is checked per request. Zero discordant decisions is required; one discordant request in 4,000 marks the action-aware key unsound and the outcome a failure, whatever the size effect.
- Equivalence margin for a tie: mean reduction within 0.05 of zero with the whole interval inside plus or minus 0.05.
- Decision rule, in scripts/analyze.py: inconclusive if fewer than 10 datastores completed or the half-width exceeds 0.02; failure if any decision disagrees; supported if the lower bound is at least 0.30; tie as above; otherwise not supported.
- Mechanism check: the mean kept share of linked policies must lie within 0.05 of 0.2 (gdrive) and 0.6 (github). A supported endpoint with a failed mechanism check is reported as "effect present, mechanism not confirmed".
- Seeds: datastore seeds 1000 to 1009; request seeds 8919 to 8928. No other randomness.

## Secondary measures

- Median per-datastore time for unsliced, scope-sliced and action-sliced cedarpy calls (wall clock, includes Python overhead).
- Allow count per datastore.
- Mean slice size under each key.

## Costs

The development run took 7.3 s for 2,000 requests. The cohort is 4,000 requests at 50 entities; expected under 1 minute of CPU, run under `prt heavy`. Disk: under 5 MB.

## Rerun tolerance

Slice sizes, reductions and decisions are deterministic given the seeds: a rerun must reproduce them exactly. Timing medians may differ by any amount and are not part of the rerun check.

## Failure handling

- A datastore whose subprocess fails is logged in progress.jsonl with its stderr and left out; if fewer than 10 per app complete, the result is inconclusive and a new run needs AMENDMENT-1.md and a new run directory.
- A decision mismatch is kept, reported with its request and seed, and ends the hypothesis as unsound.
- No result file is overwritten; corrections go in a new run directory.

## Validation scope

- Validates: slice-size effect and decision agreement for one alternative key on the two template benchmarks, at 50 entities per type, with our request sampler.
- Does not validate: Cedar's Rust slicer, the paper's request generator, other entity counts, other connection probabilities, or timing on the paper's hardware.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py extension-1`
- Novelty search on action-indexed policy slicing (XACML targets and later Cedar work): not searched at quick depth.
- The baseline at the paper's full scale (200 datastores x 500 requests x 7 sizes): not run.

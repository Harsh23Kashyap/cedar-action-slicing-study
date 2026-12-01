# Baseline fidelity: Cedar sound policy slicing (Fig. 15)

Written 2026-12-01 before the baseline ran. Verdict appended after.

## Reported

- Source: arXiv 2403.04651v2, Section 5.3, Fig. 15 (pages 21 to 22).
- Apps: gdrive-templates (4 static policies, 1 template) and github-templates (3 static policies, 5 templates); one link per (principal, resource) pair with probability 0.05.
- Setup in the paper: Cedar 3.0.1 in Rust, EC2 m5.4xlarge, 200 datastores x 500 requests per point, entity counts 5 to 50 per type.
- Ordering read off the plot (not printed numbers): at 50 entities per type, unsliced template evaluation has a median of about 490 µs (gdrive) and about 275 µs (github); with slicing both stay under about 50 µs. Unsliced time grows with entity count; sliced time stays flat.
- Soundness claim (page 12): a policy outside the slice cannot be satisfied by the request, so sliced and unsliced decisions agree. The harness asserts equal decision sequences across engines (main.rs, run_experiment).
- The authors release no timing outputs, logs or checkpoints in the cedar-examples repository, so there is nothing to replay. This baseline is a small rerun on a development slice.

## Ours

- Evaluator: cedarpy 4.12.2 (Cedar Rust core behind a Python binding) on an Apple silicon laptop, Python 3.12.13, not Cedar 3.0.1 on EC2.
- Slicing: a Python reimplementation of slicing.rs (src/slicer.py). Templates are linked by substituting the slot text, which gives the same scope constraint as a Cedar link.
- Requests: uniform action, then a uniform principal and resource of the types the schema allows for that action. The paper uses the cedar-policy-generators arbitrary_request with fuzzer bytes, so the request mix differs.
- Entities: the authors' Python generators, unmodified, called with a fixed random seed per datastore.
- Scale: development slice only, seeds 0 to 4 (5 datastores) x 100 requests, at 5 and 50 entities per type. Paper: 200 x 500 at 7 sizes.
- Timing: one cedarpy is_authorized call per request, wall clock, which includes Python call overhead. The slice PolicySet is parsed outside the timer. Timing is secondary; the primary measures are slice size and decision agreement, which do not depend on the machine.

## Tolerance

Stated before running. The baseline reproduces the reported ordering if all of these hold:

1. Decision agreement between sliced and unsliced evaluation is 100% of requests (1,000 of 1,000 per app across both sizes). Any mismatch is a failure of our reimplementation.
2. At 50 entities per type, the mean slice holds at most 10% of the policy store in both apps (the mechanism behind the flat sliced curve).
3. Linked policy count at 50 entities is at least 10 times the count at 5 entities in both apps (the quadratic link growth behind the rising unsliced curve).
4. Timing ordering at 50 entities: median unsliced time is greater than median sliced time in both apps. We do not expect absolute times within any band of the paper's microsecond values; a failure of item 4 alone is reported as a timing discrepancy, not a failure of the slicing mechanism.

## Verdict

Run results/runs/baseline-dev-1 (2026-12-01, 7.3 s, log results/baseline-dev-1.log, per-datastore rows in baseline.json and progress.jsonl). Label: actual local execution, development slice only.

| Check | gdrive-templates | github-templates | Tolerance | Result |
|---|---|---|---|---|
| Decisions agree, sliced vs unsliced | 1,000 of 1,000 | 1,000 of 1,000 | 100% | within |
| Mean slice fraction at 50 entities | 0.010 | 0.014 | at most 0.10 | within |
| Linked policies, mean at 5 then 50 entities | 6.4, then 504.6 (79x) | 3.2, then 249.6 (78x) | at least 10x | within |
| Median of per-datastore median time at 50, unsliced vs sliced | 769.5 µs vs 111.8 µs | 422.2 µs vs 84.2 µs | unsliced greater | within |

Verdict: within tolerance on all four checks. The reported ordering reproduces: unsliced time grows with entity count and sliced time stays low. Our absolute times are higher than the paper's (paper about 490 µs and 275 µs unsliced, under about 50 µs sliced, read off Fig. 15) and include Python call overhead, so they are not a match on magnitude. At 5 entities the sliced median is 68.8 µs (gdrive) and 66.5 µs (github), which we take to be mostly per-call overhead; that split was not measured.

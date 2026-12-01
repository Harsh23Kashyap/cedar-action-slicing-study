# Ideas

## Candidates

1. Action-aware slice key. Add the policy's action scope to the key and keep a policy in the slice only if the request action satisfies it (equal for `==`, equal or a descendant for `in`). Measure the drop in slice size against the paper's scope-only key, with decision agreement as a soundness check. Cost: Python only, minutes of CPU.
2. Ancestor-count stress test. The paper states slicing works when P and R have few ancestors. Raise the generators' connection probability from 0.05 and measure where the slice fraction stops being small. Cost: same tooling; outcome is a curve, harder to make a single sealed endpoint.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: XACML as described in the Cedar paper, Section 6, whose target conditions form the basis of policy indexing. If XACML targets already carry action conditions, candidate 1 is a known idea applied to Cedar, and the contribution here is only a measured slice-size effect on the paper's own benchmarks.

## Chosen hypothesis

Candidate 1. Mechanism: a linked template survives action-aware slicing only if the request action satisfies the template's action scope. Under uniform request actions and uniformly chosen templates, the expected share of linked policies kept is 1/5 = 0.2 for gdrive-templates (one read template, five actions) and (1+2+3+4+5)/25 = 0.6 for github-templates (read in triage in write in maintain in admin; one `==` template and four `in` templates).

Predictions that can be told apart:
- Supported: mean per-datastore slice-size reduction of at least 0.30 in both apps (lower 95% bound), all decisions agree, and the kept share of linked policies is within 0.05 of 0.2 and 0.6.
- Tie: reduction within 0.05 of zero.
- Mechanism wrong: reduction present but kept share outside 0.05 of the prediction.
- Unsound: any decision mismatch.

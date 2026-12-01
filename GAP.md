# Gap: Cedar sound policy slicing

## Demonstrated

- Section 3.3 defines a slice key per policy: the entity named in the principal scope and the entity named in the resource scope, or Any. A request with principal P and resource R evaluates only the policies stored under (P, ancestors of P, Any) x (R, ancestors of R, Any). The paper states this is sound: a policy outside the slice cannot be satisfied by the request.
- Section 5.3, Fig. 15: on gdrive-templates (4 static policies, 1 template) and github-templates (3 static, 5 templates), with one link per (principal, resource) pair at probability 0.05, unsliced evaluation time grows with entities per type while sliced time stays flat. Measured with Cedar 3.0.1 on EC2 m5.4xlarge, 200 datastores x 500 requests per point, 5 to 50 entities per type.
- Assumption stated in the paper: the scheme "performs well when the policy store is large, but P and R have relatively few ancestors."

## Reproducible here

- Slice size and sliced/unsliced decision agreement are machine independent and can be computed with cedarpy 4.12.2 plus a Python reimplementation of slicing.rs. Development slice run (5 datastores x 100 requests per app and size): 1,000 of 1,000 decisions agree per app; at 50 entities the mean slice holds 1.0% (gdrive) and 1.4% (github) of the store. See BASELINE_FIDELITY.md.
- Timing ordering reproduces on the laptop (unsliced median above sliced median at 50 entities), but absolute times include Python call overhead and are not comparable to the paper's.

## Weakness

- The key uses only principal and resource. The action scope is ignored, so a request for one action still evaluates every linked template whose principal and resource match, including templates for other actions. github-templates has five templates that differ only in action; gdrive-templates has one read-only template while four other actions exist.
- The paper says other schemes are possible ("e.g., which take into account the policy conditions", Section 3.3) but tests none.
- The paper measures slicing only through wall-clock time; it does not report slice sizes.

## Prior work

- The Cedar paper itself names only scope-keyed slicing and leaves other schemes untested (Section 3.3).
- Cedar Section 6 describes XACML policies as "labeled with an explicit set of target conditions that form the basis of policy indexing." XACML targets are the closest prior work met in the reading; whether they already index on action was not checked at quick depth.
- No later work was searched (quick depth).

## Outcomes

- Useful: adding the action scope to the key removes a predictable share of the slice (predicted from the action hierarchy) with no change in any decision.
- Tie: the mean per-datastore reduction in slice size is within 0.05 of zero.
- Failure: any sliced decision differs from the unsliced decision, which would mean the action-aware key is unsound.

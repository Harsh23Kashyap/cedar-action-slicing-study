# Claims

Every sentence and number that may appear on the site or in the email. Evidence pointers are relative to the package.

- C1 (separately implemented local validation): Adding the action scope to the Cedar slice key cut the slice by a mean of 0.718 on gdrive-templates (95% half-width 0.019, 10 of 10 datastores). Evidence: results/runs/extension-1/analysis.json#/0/mean_reduction, results/runs/extension-1/analysis.json#/0/ci95_halfwidth, results/extension-validation.json.
- C2 (separately implemented local validation): On github-templates the mean cut was 0.400 (95% half-width 0.018, 10 of 10 datastores). Evidence: results/runs/extension-1/analysis.json#/1/mean_reduction, results/runs/extension-1/analysis.json#/1/ci95_halfwidth, results/extension-validation.json.
- C3 (actual local execution): The sealed target was a lower 95% bound of at least 0.30 in both apps; the lower bounds were 0.700 and 0.382. Evidence: PROTOCOL.md, results/runs/extension-1/analysis.json.
- C4 (separately implemented local validation): Decisions agreed with unsliced evaluation for 4,000 of 4,000 requests under each slice key, 0 discordant. Evidence: results/runs/extension-1/extension.json, results/extension-validation.json.
- C5 (actual local execution): Mean slice size fell from 5.41 to 1.52 policies on gdrive and from 3.44 to 2.06 on github. Evidence: results/runs/extension-1/extension.json.
- C6 (actual local execution): The kept share of linked policies was 0.228 against a predicted 0.2 on gdrive and 0.577 against 0.6 on github. Evidence: results/runs/extension-1/analysis.json#/0/linked_retention, results/runs/extension-1/analysis.json#/1/linked_retention.
- C7 (clean rerun): A clean rerun matched all 20 of 20 rows exactly, timing excluded. Evidence: results/rerun.json.
- C8 (actual local execution): Our reimplementation of the paper's slicer met 4 of 4 pre-stated checks against Fig. 15 on a development slice of 5 datastores per app. Evidence: BASELINE_FIDELITY.md, results/runs/baseline-dev-1/baseline.json.
- C9 (actual local execution): Timing is wall clock with Python overhead and is not a claim about Cedar's Rust slicer. Evidence: results/runs/extension-1/extension.json.
- C10 (unrun): A novelty search and the paper-scale baseline of 200 datastores x 500 requests x 7 sizes are unrun. Evidence: PROTOCOL.md.
- C11 (actual local execution): Per datastore on gdrive-templates (seeds 1000 to 1009, 50 entities per type, 200 requests each): policies in the store, mean scope-key slice, mean action-key slice, reduction and kept share of linked policies, each as recorded in extension.json. Evidence: results/runs/extension-1/extension.json, results/extension-validation.json.
- C12 (actual local execution): Per datastore on github-templates (seeds 1000 to 1009, 50 entities per type, 200 requests each): policies in the store, mean scope-key slice, mean action-key slice, reduction and kept share of linked policies, each as recorded in extension.json. Evidence: results/runs/extension-1/extension.json, results/extension-validation.json.

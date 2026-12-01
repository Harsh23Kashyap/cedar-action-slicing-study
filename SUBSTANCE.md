# Substance

## What an expert learns

On the Cedar paper's two template benchmarks, keying the slice on the request action as well as principal and resource cuts the scope-only slice by 0.718 (gdrive) and 0.400 (github) with 4,000 of 4,000 decisions unchanged per key, and the cut matches a simple prediction from each template's action scope.

## Strongest objection

The size of the cut follows from our uniform request sampler and from how many actions each template names, so it says little about real request traffic, and with slices already near 1% of the store, the measured time gain in Cedar's Rust evaluator is unknown. Indexing policies by action is also an old idea (XACML targets), and no novelty search was done.

## Auditor verdict

Accept (stage 17, 2026-12-01). The 0.718 and 0.400 cuts, the 4,000 of 4,000 agreement per key and the kept shares 0.228 and 0.577 recompute from results/runs/extension-1; the validator and the clean rerun both pass. Not thin. The privacy scan failed first on 5 absolute paths and passes after amendment 1 (130 files, 0 findings), see AUDIT.md.

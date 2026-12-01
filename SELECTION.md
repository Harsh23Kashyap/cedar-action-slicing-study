# Paper selection: Michael Hicks, UPenn

Checked 2026-12-01. Speed-first rule (Harsh, 1 Dec): at most 2 candidates, take the first that passes the feasibility gate. No eligibility pre-screen file exists for this professor in tracker/eligibility (checked 2026-12-01), so nothing was inherited unverified.

## Candidate 1: Cedar: A New Language for Expressive, Fast, Safe, and Analyzable Authorization

- Venue and year: OOPSLA 2024 (PACMPL 8, OOPSLA1), DOI 10.1145/3649835. Extended version arXiv 2403.04651v2, 8 Mar 2024.
- Open-access URL: https://arxiv.org/abs/2403.04651v2
- Authorship (verified on page 1 of the arXiv PDF): 15 authors in alphabetical order. Michael Hicks is author 6 of 15, affiliation "Amazon Web Services, USA". Co-authors: Joseph W. Cutler (University of Pennsylvania), Craig Disselkoen, Aaron Eline, Shaobo He, Kesha Hietala, John Kastner, Darin McAdams, Neha Rungta, Emina Torlak, Andrew M. Wells (all Amazon Web Services), Kyle Headley (Unaffiliated), Eleftherios Ioannidis (University of Pennsylvania), Anwar Mamat (University of Maryland), Matt McCutchen (Unaffiliated). The paper predates his Penn appointment.
- Code: https://github.com/cedar-policy/cedar-examples, folder oopsla2024-benchmarks, commit 99280344d5500be00940102033053cfdaee29a86. LICENSE file read: Apache License 2.0.
- Data: none downloaded. Entity stores and requests are produced by the Python generators in oopsla2024-benchmarks/generators (Apache 2.0, same repo). Policies and schemas are in oopsla2024-benchmarks/benches (Apache 2.0).
- Python route: cedarpy 4.12.2 on PyPI ships macOS arm64 wheels for CPython 3.11 to 3.13; its repository LICENSE (https://raw.githubusercontent.com/k9securityio/cedar-py/main/LICENSE) is Apache License 2.0. npm alternative: @cedar-policy/cedar-wasm 4.15.0, license Apache-2.0 per the npm registry.
- Feasibility gate:
  - Authorship: pass (author, AWS affiliation).
  - Access: pass (arXiv PDF and LaTeX source on disk in cache/study-016).
  - Artifact: the official harness fails the gate (Docker plus Rust plus Go, cedar-spec submodule). The result chosen below needs only Cedar evaluation and the slicing index, so it can be rebuilt with pip cedarpy plus a Python reimplementation of the 138-line slicing.rs index. Pass on that route.
  - Data: pass (public generators, Apache 2.0).
  - Compute fit: Fig. 15 uses 200 datastores x 500 requests per point. A scaled run with fewer datastores per point is estimated to fit in under 30 minutes on CPU; this estimate is unrun.
  - Scale: the effect in Fig. 15 is the growth of unsliced template evaluation with entity count (about 500 µs at 50 entities for gdrive-templates against under 50 µs with slicing). The number of policies in the slice is a count that does not depend on the machine, so the effect can be shown by slice size and decision agreement, with timing as a secondary measure.
  - Timing caveat: the paper's whole evaluation (Fig. 14, Fig. 15, Table 1) is wall-clock timing. Fig. 15 is chosen because its mechanism has a deterministic proxy (policies evaluated per request) and needs no third-party engine. cedarpy call overhead will inflate absolute times, so only relative growth is comparable.
- Gate result: pass via the pip route, with the caveats above.
- Substance scores: scientific value 22/30 (sound slicing is a core design claim of the language), centrality 18/25 (Section 3.3 and 5.3; Hicks is one of 15 authors), headroom 14/20 (the paper tests one key scheme on two template encodings; other schemes are named as possible but not tested), scale invariance 11/15 (slice size is machine independent; timing is not), application and fit 7/10 (authorization and policy analysis are his current security research area). Total 72/100.

## Candidate 2: Verified optimization in a quantum intermediate representation (VOQC)

- Authorship, venue and year not verified in this session, because candidate 1 passed first; verify on https://mhicks.me/papers/mwh.html before any use.
- Feasibility gate: not evaluated. The released optimizer is OCaml extracted from Coq and its Python binding builds an OCaml library from source, which the card asks to avoid. Recorded only as the fallback.

## Chosen paper

Chosen: Candidate 1, Cedar (arXiv 2403.04651v2). Selected because it is the first of the two that passes the gate with pip code and public generators, it is already on disk, and the reproduced result (Fig. 15, sound policy slicing on gdrive-templates and github-templates) has a machine-independent measure. Candidate 2 was not needed.

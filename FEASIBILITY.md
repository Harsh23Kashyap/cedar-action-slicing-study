# Feasibility

Checked 2026-12-01 on the owner's Apple silicon laptop (macOS, Darwin 25.6.0).

## Tools

- uv 0.11.31 (Homebrew), Python 3.12.13 managed by uv.
- cedarpy 4.12.2 (Apache 2.0), wheel cp312 macosx_11_0_arm64, sha256 bb52e8af010ee7bd3a4c227d7b20be392085900cd6ef554b0d662e265ed45895 per environment/uv.lock.
- numpy 2.1.3, pytest 8.3.4.
- Lockfile: environment/uv.lock, sha256 f819c14405682bbf4833856e96e7509130d13367865e5930740f52dc3b7733b5.

## Install commands used

```
cd environment
uv lock
uv sync
```

The virtual environment is 38 MB and stays in environment/.venv (not part of any public file).

## Pinned inputs

cedar-examples commit 99280344d5500be00940102033053cfdaee29a86, in cache/study-016/cedar-examples/oopsla2024-benchmarks (Apache 2.0, used in place, not copied):

| File | sha256 |
|---|---|
| generators/gdrive_templates_entity_generator.py | 3924d81bf07c747faadfe7eb0e7d9dc51ffd6710e5108191de3ac2e9748453cf |
| generators/github_templates_entity_generator.py | b6e30619da1188e12abe90ae441766308232d8b7778a6c958d59d2bc2d817d0b |
| benches/gdrive-templates/cedar/gdrive-templates.cedarschema.json | 271b13e22c81e949ef68db85fae6c7597d073ce6918493c97cec97e1962de7bb |
| benches/gdrive-templates/cedar/policies.cedar | 93deecc76f906902eea50f8ab8a17c3cda267ea360ef19a14566c075b634d87d |
| benches/github-templates/cedar/github-templates.cedarschema.json | cc8fbc1959fb7887d50b0cd388cdfba1ee07fb72d566a75e5cf030e91f942a57 |
| benches/github-templates/cedar/policies.cedar | 392218bcb5137f14bdd380f3c4675a8577ef04062bd89e416777291a96fac9f3 |
| src/slicing.rs (read, reimplemented in src/slicer.py) | fc7d419b0f611eba23c52a4ef24a716d34c703545928063675086ccbb20a93c2 |

## Preflight

- cedarpy imports; PolicySet.from_str and Entities.from_json_str parse once and are reused across calls, so policy parsing is outside the timed call for the full store.
- Smoke test (1 datastore x 20 requests at 50 entities per type, both apps): 20 of 20 decisions agree across unsliced, scope-sliced and action-sliced evaluation.
- tests/test_slicer.py: 6 of 6 passed (pytest 8.3.4, 1.19 s).
- Development baseline (20 datastores, 2,000 requests in total): 7.3 s wall clock under prt heavy.
- Not used: the authors' Rust harness (needs Docker, Rust and Go) and the npm cedar-wasm fallback.

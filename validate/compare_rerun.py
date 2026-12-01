"""Compare a clean rerun directory against the sealed run under PROTOCOL.md's rerun tolerance.

Slice sizes, reductions, counts, decisions and verdicts must match exactly; timing fields are excluded.
Usage: python3 validate/compare_rerun.py results/runs/extension-1 results/runs/rerun-1 [results/rerun.json]
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIMING = ["seconds", "median_us_unsliced", "median_us_sliced", "median_us_action_sliced"]


def strip(rows):
    return [{k: v for k, v in r.items() if k not in TIMING} for r in rows]


def main(orig, new, out_path):
    diffs = []
    a = strip(json.load(open(os.path.join(orig, "extension.json"))))
    b = strip(json.load(open(os.path.join(new, "extension.json"))))
    if len(a) != len(b):
        diffs.append(f"row count {len(a)} vs {len(b)}")
    for x, y in zip(a, b):
        for k in sorted(set(x) | set(y)):
            if x.get(k) != y.get(k):
                diffs.append(f"extension.json {x.get('app')}-{x.get('seed')} {k}: {x.get(k)} vs {y.get(k)}")
    aa = json.load(open(os.path.join(orig, "analysis.json")))
    ab = json.load(open(os.path.join(new, "analysis.json")))
    if aa != ab:
        diffs.append("analysis.json differs")
    run = os.path.basename(new)
    cmd = ("cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env "
           "PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "
           "../projects/study-016/environment/.venv/bin/python -B "
           f"../projects/study-016/scripts/run_extension.py {run}")
    out = {"label": "clean rerun",
           "environment": "same locked environment/.venv (uv.lock, no rebuild); __pycache__ removed, "
                          f"PYTHONDONTWRITEBYTECODE=1, python -B, PYTHONNOUSERSITE=1; new run directory results/runs/{run}",
           "commands": [cmd,
                        f"python3 validate/compare_rerun.py {os.path.relpath(orig, PKG)} {os.path.relpath(new, PKG)} {os.path.relpath(out_path, PKG)}"],
           "original": os.path.relpath(orig, PKG), "rerun": os.path.relpath(new, PKG),
           "methods_rerun": ["scope-only slice (control)", "action-aware slice", "unsliced cedarpy evaluation"],
           "compared": ["extension.json[*] all fields except timings (20 rows)", "analysis.json (both apps, all fields)"],
           "excluded_fields": TIMING,
           "tolerances": {"all compared fields": "exact (PROTOCOL.md Rerun tolerance)"},
           "matched": not diffs, "differences": diffs}
    path = out_path
    if os.path.exists(path):
        sys.exit(f"refusing to overwrite {path}")
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"matched": not diffs, "differences": len(diffs), "rows": len(b)}))


if __name__ == "__main__":
    out_arg = sys.argv[3] if len(sys.argv) > 3 else os.path.join("results", "rerun.json")
    main(os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), os.path.join(PKG, out_arg))

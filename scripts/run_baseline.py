"""Baseline on the development slice only (seeds 0 to 4). Writes a new run directory; never overwrites."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "toolkit"))
from prt.integrity import append_progress, open_new  # noqa: E402
from experiment import measure  # noqa: E402

DEV_SEEDS = range(0, 5)
SIZES = (5, 50)
NREQ = 100


def main(run_name):
    out_dir = os.path.join(PKG, "results", "runs", run_name)
    if os.path.exists(out_dir):
        sys.exit(f"refusing to overwrite {out_dir}")
    os.makedirs(out_dir)
    rows = []
    for app in ("gdrive-templates", "github-templates"):
        for n in SIZES:
            for seed in DEV_SEEDS:
                t0 = time.time()
                rec = measure(app, n, seed, NREQ)
                rec["seconds"] = round(time.time() - t0, 2)
                rows.append(rec)
                append_progress(os.path.join(out_dir, "progress.jsonl"), rec)
    with open_new(os.path.join(out_dir, "baseline.json")) as f:
        json.dump(rows, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "baseline-dev-1")

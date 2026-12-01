"""Sealed extension run: action-aware slice key against the paper's scope-only key (PROTOCOL.md).

Checks the seal before starting and writes a new run directory; never overwrites results.
"""
import json
import os
import subprocess
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "toolkit"))
from prt.integrity import append_progress, check_seal, open_new, run_with_receipt  # noqa: E402

APPS = ("gdrive-templates", "github-templates")
EVAL_SEEDS = range(1000, 1010)
ENTITIES = 50
NREQ = 200


def one(app, seed):
    from experiment import measure
    print(json.dumps(measure(app, ENTITIES, seed, NREQ)))


def main(run_name):
    problems = check_seal(PKG)
    if problems:
        sys.exit("seal check failed: " + "; ".join(problems))
    out_dir = os.path.join(PKG, "results", "runs", run_name)
    if os.path.exists(out_dir):
        sys.exit(f"refusing to overwrite {out_dir}")
    os.makedirs(os.path.join(out_dir, "receipts"))
    rows = []
    for app in APPS:
        for seed in EVAL_SEEDS:
            t0 = time.time()
            cmd = [sys.executable, os.path.abspath(__file__), "--one", app, str(seed)]
            rc = run_with_receipt(cmd, os.path.join(out_dir, "receipts", f"{app}-{seed}.json.gz"), cwd=PKG)
            if rc["returncode"] != 0:
                append_progress(os.path.join(out_dir, "progress.jsonl"), {"app": app, "seed": seed, "failed": rc["stderr"][-2000:]})
                continue
            rec = json.loads(rc["stdout"])
            rec["seconds"] = round(time.time() - t0, 2)
            rows.append(rec)
            append_progress(os.path.join(out_dir, "progress.jsonl"), rec)
    with open_new(os.path.join(out_dir, "extension.json")) as f:
        json.dump(rows, f, indent=1)
    subprocess.run([sys.executable, os.path.join(PKG, "scripts", "analyze.py"), out_dir], check=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--one":
        one(sys.argv[2], int(sys.argv[3]))
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else "extension-1")

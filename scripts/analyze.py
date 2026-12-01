"""Primary endpoint analysis fixed in PROTOCOL.md. Writes analysis.json into the run directory."""
import json
import math
import os
import statistics
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "toolkit"))
from prt.integrity import open_new  # noqa: E402

T975 = {2: 12.706, 3: 4.303, 4: 3.182, 5: 2.776, 6: 2.571, 7: 2.447, 8: 2.365, 9: 2.306, 10: 2.262}
PREDICTED_RETENTION = {"gdrive-templates": 0.2, "github-templates": 0.6}
TARGET, TIE, FLOOR, MECH_TOL = 0.30, 0.05, 0.02, 0.05


def summarize(rows, app):
    r = [x for x in rows if x["app"] == app]
    red = [x["reduction_action_vs_scope"] for x in r]
    n = len(red)
    mean = statistics.fmean(red) if red else None
    half = T975.get(n, 1.96) * statistics.stdev(red) / math.sqrt(n) if n > 1 else None
    agree = sum(x["agree_action"] for x in r) == sum(x["requests"] for x in r) and sum(x["agree_scope"] for x in r) == sum(x["requests"] for x in r)
    retention = statistics.fmean(x["linked_retention_action"] for x in r) if r else None
    if n < 10 or half is None or half > FLOOR:
        verdict = "inconclusive"
    elif not agree:
        verdict = "failure: decision mismatch"
    elif mean - half >= TARGET:
        verdict = "supported"
    elif abs(mean) + half <= TIE:
        verdict = "tie"
    else:
        verdict = "not supported"
    return {"app": app, "datastores": n, "mean_reduction": mean, "ci95_halfwidth": half, "all_decisions_agree": agree,
            "linked_retention": retention, "predicted_retention": PREDICTED_RETENTION[app],
            "mechanism_check": None if retention is None else abs(retention - PREDICTED_RETENTION[app]) <= MECH_TOL,
            "verdict": verdict}


def main(run_dir):
    rows = json.load(open(os.path.join(run_dir, "extension.json")))
    out = [summarize(rows, app) for app in PREDICTED_RETENTION]
    with open_new(os.path.join(run_dir, "analysis.json")) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])

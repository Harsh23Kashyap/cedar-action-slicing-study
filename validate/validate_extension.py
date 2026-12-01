"""Independent validator for the sealed extension run (PROTOCOL.md).

Reads only raw run outputs: receipts, progress.jsonl, extension.json and analysis.json.
It does not import src/ or scripts/. Writes results/<name>-validation.json.

Usage: python3 validate/validate_extension.py results/runs/extension-1 extension
"""
import copy
import gzip
import hashlib
import json
import math
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPS = ["gdrive-templates", "github-templates"]
EVAL_SEEDS = list(range(1000, 1010))
DEV_SEEDS = set(range(0, 5))
ENTITIES, NREQ = 50, 200
T_9 = 2.262157
TARGET, TIE, FLOOR, MECH_TOL = 0.30, 0.05, 0.02, 0.05
PREDICTED = {"gdrive-templates": 0.2, "github-templates": 0.6}
TOL = 1e-9


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def load(run_dir):
    rows = json.load(open(os.path.join(run_dir, "extension.json")))
    analysis = json.load(open(os.path.join(run_dir, "analysis.json")))
    progress = [json.loads(line) for line in open(os.path.join(run_dir, "progress.jsonl")) if line.strip()]
    receipts = {}
    rdir = os.path.join(run_dir, "receipts")
    for name in sorted(os.listdir(rdir)):
        receipts[name] = json.load(gzip.open(os.path.join(rdir, name)))
    return rows, analysis, progress, receipts


def close(a, b):
    return a is not None and b is not None and abs(a - b) <= TOL


def recompute(rows):
    out = {}
    for app in APPS:
        r = [x for x in rows if x["app"] == app]
        red = [1 - x["mean_slice_action"] / x["mean_slice_scope"] for x in r]
        n = len(red)
        mean = statistics.fmean(red) if n else None
        half = T_9 * statistics.stdev(red) / math.sqrt(n) if n == 10 else None
        agree = all(x["agree_scope"] == x["requests"] and x["agree_action"] == x["requests"] for x in r)
        retention = statistics.fmean(x["linked_retention_action"] for x in r) if n else None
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
        out[app] = {"datastores": n, "mean_reduction": mean, "ci95_halfwidth": half,
                    "lower_bound": None if half is None else mean - half, "all_decisions_agree": agree,
                    "linked_retention": retention,
                    "mechanism_check": retention is not None and abs(retention - PREDICTED[app]) <= MECH_TOL,
                    "verdict": verdict, "decisions_checked": sum(x["requests"] for x in r)}
    return out


def check(rows, analysis, progress, receipts):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    keys = [(x["app"], x["seed"]) for x in rows]
    expected = [(a, s) for a in APPS for s in EVAL_SEEDS]
    add("membership and order: 10 eval seeds per app, protocol order", keys == expected, f"{len(keys)} rows")
    add("split: no development seed in the cohort", not any(s in DEV_SEEDS for _, s in keys))
    add("design: 50 entities and 200 requests per datastore",
        all(x["entities_per_type"] == ENTITIES and x["requests"] == NREQ for x in rows))

    rec_ok, rec_detail = True, []
    for x in rows:
        name = f"{x['app']}-{x['seed']}.json.gz"
        rc = receipts.get(name)
        if rc is None or rc["returncode"] != 0 or rc["cmd"][-2:] != [x["app"], str(x["seed"])]:
            rec_ok = False
            rec_detail.append(name)
            continue
        raw = json.loads(rc["stdout"])
        if {k: v for k, v in x.items() if k != "seconds"} != raw:
            rec_ok = False
            rec_detail.append(name)
    add("receipts: each row equals its receipt stdout, exit 0", rec_ok and len(receipts) == len(rows),
        f"{len(receipts)} receipts; mismatched: {rec_detail}")
    add("progress.jsonl equals extension.json row for row", progress == rows, f"{len(progress)} lines")

    ident = []
    for x in rows:
        if x["static"] + x["linked"] != x["total_policies"]:
            ident.append(f"{x['app']}-{x['seed']} total")
        if not close(x["slice_fraction_scope"], x["mean_slice_scope"] / x["total_policies"]):
            ident.append(f"{x['app']}-{x['seed']} fraction")
        if not close(x["reduction_action_vs_scope"], 1 - x["mean_slice_action"] / x["mean_slice_scope"]):
            ident.append(f"{x['app']}-{x['seed']} reduction")
        if not (0 <= x["allow"] <= x["requests"] and x["mean_slice_action"] <= x["mean_slice_scope"]):
            ident.append(f"{x['app']}-{x['seed']} bounds")
        if not (0 <= x["linked_retention_action"] <= 1):
            ident.append(f"{x['app']}-{x['seed']} retention")
    add("identities: total = static + linked, fraction, reduction, action slice <= scope slice", not ident, str(ident))

    rec = recompute(rows)
    by_app = {a["app"]: a for a in analysis} if isinstance(analysis, list) else {}
    for app in APPS:
        a, r = by_app.get(app), rec[app]
        ok = a is not None and a["datastores"] == r["datastores"] and close(a["mean_reduction"], r["mean_reduction"]) \
            and r["ci95_halfwidth"] is not None and abs(a["ci95_halfwidth"] - r["ci95_halfwidth"]) <= 1e-5 and a["all_decisions_agree"] == r["all_decisions_agree"] \
            and close(a["linked_retention"], r["linked_retention"]) and a["mechanism_check"] == r["mechanism_check"] \
            and a["verdict"] == r["verdict"]
        add(f"primary endpoint recomputed: {app}", ok,
            f"n {r['datastores']}, mean {r['mean_reduction']}, half-width {r['ci95_halfwidth']}, verdict {r['verdict']}")
    add("decisions: zero discordant of 4,000 per slice",
        all(rec[a]["all_decisions_agree"] for a in APPS) and sum(rec[a]["decisions_checked"] for a in APPS) == 4000)
    return checks, rec


def corruptions(rows, analysis, progress, receipts):
    tests = []

    def attempt(name, r, a, p, rc):
        cks, _ = check(r, a, p, rc)
        tests.append({"name": name, "rejected": not all(c["ok"] for c in cks)})

    r = copy.deepcopy(rows)
    r[0], r[1] = r[1], r[0]
    attempt("reorder two datastore rows", r, analysis, progress, receipts)

    r = copy.deepcopy(rows)
    r[3]["mean_slice_action"] += 0.5
    r[3]["reduction_action_vs_scope"] = 1 - r[3]["mean_slice_action"] / r[3]["mean_slice_scope"]
    attempt("score change: one datastore's action slice size and reduction", r, analysis, progress, receipts)

    a = copy.deepcopy(analysis)
    a[1]["mean_reduction"] += 0.01
    attempt("score change: reported mean reduction", rows, a, progress, receipts)

    r = copy.deepcopy(rows)
    r[2]["seed"] = 3
    attempt("membership change: development seed swapped in", r, analysis, progress, receipts)

    r = copy.deepcopy(rows)
    del r[-1]
    attempt("membership change: one datastore dropped", r, analysis, progress, receipts)

    r = copy.deepcopy(rows)
    r[5]["app"] = "github-templates"
    attempt("label flip: app label on one row", r, analysis, progress, receipts)

    a = copy.deepcopy(analysis)
    a[0]["verdict"] = "not supported"
    attempt("label flip: verdict", rows, a, progress, receipts)

    r = copy.deepcopy(rows)
    r[7]["agree_action"] -= 1
    attempt("decision change: one discordant request", r, analysis, progress, receipts)
    return tests


def main(run_dir, name):
    run_dir = os.path.abspath(run_dir)
    rows, analysis, progress, receipts = load(run_dir)
    checks, rec = check(rows, analysis, progress, receipts)
    tests = corruptions(rows, analysis, progress, receipts)
    inputs = {}
    for f in ["extension.json", "analysis.json", "progress.jsonl"] + [os.path.join("receipts", n) for n in sorted(receipts)]:
        p = os.path.join(run_dir, f)
        inputs[os.path.relpath(p, PKG)] = sha256(p)
    freeze = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    seal_ok = all(sha256(os.path.join(PKG, f)) == h for f, h in freeze["files"].items())
    checks.append({"name": "seal: frozen files unchanged", "ok": seal_ok, "detail": f"{len(freeze['files'])} files"})
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    out = {"validator": "validate/validate_extension.py", "inputs": inputs, "passed": passed,
           "checks": checks, "corruption_tests": tests,
           "recomputed": {"primary_endpoint": {a: rec[a]["mean_reduction"] for a in APPS},
                          "per_app": rec}}
    path = os.path.join(PKG, "results", f"{name}-validation.json")
    if os.path.exists(path):
        sys.exit(f"refusing to overwrite {path}")
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"passed": passed, "checks_ok": sum(c["ok"] for c in checks), "checks": len(checks),
                      "rejected": sum(t["rejected"] for t in tests), "corruptions": len(tests)}))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))

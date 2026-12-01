"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = "results/runs/extension-1"


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def case_display(r):
    return {"seed": str(r["seed"]), "total": str(r["total_policies"]), "slice_scope": f"{r['mean_slice_scope']:.3f}",
            "slice_action": f"{r['mean_slice_action']:.3f}", "reduction": f"{r['reduction_action_vs_scope']:.3f}",
            "retention": f"{r['linked_retention_action']:.3f}", "requests": str(r["requests"]), "agree_scope": str(r["agree_scope"]),
            "agree_action": str(r["agree_action"])}


def app_display(a):
    return {"mean_reduction": f"{a['mean_reduction']:.3f}", "halfwidth": f"{a['ci95_halfwidth']:.3f}",
            "lower": f"{a['mean_reduction'] - a['ci95_halfwidth']:.3f}", "datastores": str(a["datastores"])}


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = load("claims.json")["claims"]
    backed = {v for c in claims for v in c["display_values"]}
    rows = load(f"{RUN}/extension.json")
    analysis = load(f"{RUN}/analysis.json")
    cases = []
    for r in rows:
        d = case_display(r)
        missing = [v for v in d.values() if v not in backed]
        assert not missing, f"{r['app']} {r['seed']}: {missing} not in claims.json display_values"
        cases.append({"app": r["app"], "seed": r["seed"], "total_policies": r["total_policies"], "linked": r["linked"],
                      "mean_slice_scope": r["mean_slice_scope"], "mean_slice_action": r["mean_slice_action"],
                      "reduction_action_vs_scope": r["reduction_action_vs_scope"], "linked_retention_action": r["linked_retention_action"],
                      "requests": r["requests"], "agree_scope": r["agree_scope"], "agree_action": r["agree_action"], "display": d})
    apps = []
    for a in analysis:
        d = app_display(a)
        missing = [v for v in d.values() if v not in backed]
        assert not missing, f"{a['app']}: {missing} not in claims.json display_values"
        apps.append({"app": a["app"], "datastores": a["datastores"], "mean_reduction": a["mean_reduction"],
                     "ci95_halfwidth": a["ci95_halfwidth"], "verdict": a["verdict"], "display": d})
    data = {"schema": 1, "package_version": "1.0.0", "run": RUN, "target_lower_bound": 0.30,
            "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims], "apps": apps, "cases": cases}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "cases")


if __name__ == "__main__":
    main()

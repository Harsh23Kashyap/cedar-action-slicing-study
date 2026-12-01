"""Check a case note exported from the bench against the site's data.json. Exit 0 only if every field matches."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def check(note, data):
    problems = []
    if note.get("kind") != "case-note":
        problems.append("kind is not case-note")
    if note.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match data.json")
    if note.get("package_version") != data["package_version"]:
        problems.append("package_version does not match")
    known = {c["id"] for c in data["claims"]}
    ids = note.get("claim_ids") or []
    if not ids or any(i not in known for i in ids):
        problems.append(f"claim_ids {ids} are empty or unknown")
    cases = {(c["app"], c["seed"]): c for c in data["cases"]}
    for part in ("case", "compare"):
        entry = note.get(part) or {}
        src = cases.get((entry.get("app"), entry.get("seed")))
        if not src:
            problems.append(f"{part}: no such datastore")
            continue
        for k, v in src["display"].items():
            if k == "seed":
                continue
            if entry.get(k) != v:
                problems.append(f"{part}.{k} is {entry.get(k)!r}, data.json has {v!r}")
    return problems


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: check_export.py <case-note.json>")
    path = next((p for p in CANDIDATES if os.path.exists(p)), None)
    if not path:
        sys.exit("data.json not found; run npm run build in website/ first")
    data = json.load(open(path))
    note = json.load(open(sys.argv[1]))
    problems = check(note, data)
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", note.get("case", {}).get("app"), note.get("case", {}).get("seed"))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()

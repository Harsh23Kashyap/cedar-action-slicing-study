"""Scope-keyed policy slicing (Cedar paper, Section 3.3; slicing.rs) and an action-aware variant.

Templates are linked by substituting slot text, which yields the same scope as a Cedar link.
"""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import random
import re
import time

import cedarpy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
BENCH = os.environ.get(
    "STUDY016_BENCH",
    os.path.join(ROOT, "cache", "study-016", "cedar-examples", "oopsla2024-benchmarks"),
)
APPS = {
    "gdrive-templates": ("gdrive_templates_entity_generator.py", lambda n: (n, n, n, n, 0.05)),
    "github-templates": ("github_templates_entity_generator.py", lambda n: (n, n, n, n, 0.05)),
}
SCOPE = re.compile(r'^\s*(principal|resource)\s*(==|in)\s*([A-Za-z_:]+::"[^"]*")\s*$')
ACTION = re.compile(r'^\s*action\s*(==|in)\s*(.+?)\s*$', re.S)
UID = re.compile(r'([A-Za-z_]+)::"([^"]*)"')


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def uid_str(e):
    e = e.get("__entity", e)
    return f'{e["type"]}::"{e["id"]}"'


def split_policies(text):
    text = "\n".join(line.split("//")[0] for line in text.splitlines())
    return [s.strip() + ";" for s in text.split(";") if s.strip()]


def scope_parts(policy):
    head = policy[policy.index("(") + 1: policy.index(")", policy.index("("))]
    depth, parts, cur = 0, [], ""
    for ch in head:
        depth += ch == "["
        depth -= ch == "]"
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    return [p.strip() for p in parts]


def policy_key(policy):
    """(principal key, resource key, action spec); None means Any, as in SliceKey::for_policy."""
    p, a, r = scope_parts(policy)
    keys = []
    for part in (p, r):
        m = SCOPE.match(part)
        keys.append(m.group(3) if m and "?" not in part else None)
    m = ACTION.match(a)
    action = None
    if m:
        action = (m.group(1), frozenset(f'Action::"{i}"' for _, i in UID.findall(m.group(2))))
    return keys[0], keys[1], action


def load_generator(app):
    path = os.path.join(BENCH, "generators", APPS[app][0])
    spec = importlib.util.spec_from_file_location(app.replace("-", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, path


def closure(parents):
    out = {}

    def visit(u, stack=()):
        if u in out:
            return out[u]
        acc = set()
        for q in parents.get(u, ()):
            if q not in stack:
                acc |= {q} | visit(q, stack + (u,))
        out[u] = acc
        return acc

    for u in parents:
        visit(u)
    return out


class Store:
    """One generated datastore: entities, static policies, linked template policies."""

    def __init__(self, app, n, seed):
        mod, _ = load_generator(app)
        random.seed(seed)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build_entities(*APPS[app][1](n))
        raw = json.loads(buf.getvalue())
        schema = json.load(open(os.path.join(BENCH, "benches", app, "cedar", f"{app}.cedarschema.json")))
        ns = schema[next(iter(schema))]
        self.app, self.n, self.seed = app, n, seed
        self.actions = ns["actions"]
        policies = split_policies(open(os.path.join(BENCH, "benches", app, "cedar", "policies.cedar")).read())
        templates = {}
        self.static = []
        for pol in policies:
            m = re.search(r'@id\("([^"]+)"\)', pol)
            if "?principal" in pol or "?resource" in pol:
                templates[m.group(1)] = re.sub(r'@id\("[^"]+"\)\s*', "", pol)
            else:
                self.static.append(re.sub(r'@id\("[^"]+"\)\s*', "", pol))
        self.linked = []
        ents = []
        for e in raw:
            if e["uid"]["__entity"]["type"] == "TemplateLink":
                at = e["attrs"]
                body = templates[at["template_name"]]
                body = body.replace("?principal", uid_str(at["principal"])).replace("?resource", uid_str(at["resource"]))
                self.linked.append(body)
            else:
                ents.append({"uid": e["uid"]["__entity"], "attrs": e["attrs"], "parents": [p["__entity"] for p in e["parents"]]})
        for a, spec in self.actions.items():
            ents.append({"uid": {"type": "Action", "id": a}, "attrs": {},
                         "parents": [{"type": "Action", "id": p["id"]} for p in spec.get("memberOf", [])]})
        self.entities_json = ents
        self.entities = cedarpy.Entities.from_json_str(json.dumps(ents))
        self.anc = closure({uid_str(e["uid"]): [uid_str(p) for p in e["parents"]] for e in ents})
        self.by_type = {}
        for e in ents:
            self.by_type.setdefault(e["uid"]["type"], []).append(uid_str(e["uid"]))
        self.all_policies = self.static + self.linked
        self.keys = [policy_key(p) for p in self.all_policies]
        self.full = cedarpy.PolicySet.from_str("\n".join(self.all_policies))
        self.index = {}
        for i, (pk, rk, _) in enumerate(self.keys):
            self.index.setdefault((pk, rk), []).append(i)

    def requests(self, count, seed):
        rng = random.Random(seed)
        names = sorted(self.actions)
        out = []
        for _ in range(count):
            a = rng.choice(names)
            at = self.actions[a]["appliesTo"]
            p = rng.choice(sorted(u for t in at["principalTypes"] for u in self.by_type.get(t, [])))
            r = rng.choice(sorted(u for t in at["resourceTypes"] for u in self.by_type.get(t, [])))
            out.append((p, f'Action::"{a}"', r))
        return out

    def slice_scope(self, req):
        """slicing.rs get_slice: keys (P, ancestors(P), Any) x (R, ancestors(R), Any)."""
        p, _, r = req
        ps = [p, None] + sorted(self.anc.get(p, ()))
        rs = [r, None] + sorted(self.anc.get(r, ()))
        return sorted(i for kp in ps for kr in rs for i in self.index.get((kp, kr), ()))

    def action_matches(self, spec, action):
        if spec is None:
            return True
        op, targets = spec
        if op == "==":
            return action in targets
        return bool(({action} | self.anc.get(action, set())) & targets)

    def slice_action(self, req):
        return [i for i in self.slice_scope(req) if self.action_matches(self.keys[i][2], req[1])]


def to_request(req):
    def ref(s):
        t, i = UID.match(s).groups()
        return f'{t}::"{i}"'
    return {"principal": ref(req[0]), "action": ref(req[1]), "resource": ref(req[2]), "context": {}}


def decide(policyset, store, req):
    t0 = time.perf_counter_ns()
    res = cedarpy.is_authorized(to_request(req), policyset, store.entities)
    return res.decision == cedarpy.Decision.Allow, (time.perf_counter_ns() - t0) / 1000.0

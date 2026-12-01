import json
import os
import subprocess
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import analyze  # noqa: E402
from experiment import measure  # noqa: E402
from slicer import Store, policy_key  # noqa: E402


def test_policy_key_matches_slicing_rs():
    assert policy_key('permit (principal in User::"u", action == Action::"read", resource in Folder::"f");') == (
        'User::"u"', 'Folder::"f"', ("==", frozenset({'Action::"read"'})))
    assert policy_key('permit (principal, action, resource) when { true };') == (None, None, None)
    p, r, a = policy_key('permit (principal, action in [Action::"read", Action::"write"], resource);')
    assert (p, r) == (None, None) and a == ("in", frozenset({'Action::"read"', 'Action::"write"'}))


def test_action_slice_is_subset_of_scope_slice():
    store = Store("github-templates", 10, 3)
    for q in store.requests(30, 4):
        assert set(store.slice_action(q)) <= set(store.slice_scope(q))


def test_action_hierarchy_in_matches_ancestors():
    store = Store("github-templates", 5, 0)
    assert store.action_matches(("in", frozenset({'Action::"write"'})), 'Action::"read"')
    assert not store.action_matches(("in", frozenset({'Action::"read"'})), 'Action::"write"')
    assert not store.action_matches(("==", frozenset({'Action::"triage"'})), 'Action::"read"')


def test_sliced_decisions_agree_small():
    for app in ("gdrive-templates", "github-templates"):
        rec = measure(app, 10, 11, 40, timing=False)
        assert rec["agree_scope"] == rec["agree_action"] == 40


def test_analysis_inconclusive_below_cohort():
    rows = [{"app": "github-templates", "reduction_action_vs_scope": 0.4, "agree_scope": 1, "agree_action": 1,
             "requests": 1, "linked_retention_action": 0.6}] * 3
    assert analyze.summarize(rows, "github-templates")["verdict"] == "inconclusive"


def test_extension_runner_refuses_without_valid_seal(tmp_path):
    freeze = os.path.join(PKG, "results", "freeze.json")
    if not os.path.exists(freeze):
        proc = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run_extension.py"), "never-made"],
                              capture_output=True, text=True)
        assert proc.returncode != 0
        assert not os.path.exists(os.path.join(PKG, "results", "runs", "never-made"))

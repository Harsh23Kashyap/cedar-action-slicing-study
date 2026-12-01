"""Per-datastore measurements shared by the baseline and extension runners."""
import statistics

import cedarpy

from slicer import Store, decide


def policyset(store, idx):
    return cedarpy.PolicySet.from_str("\n".join(store.all_policies[i] for i in idx))


def measure(app, n, seed, nreq, timing=True):
    store = Store(app, n, seed)
    reqs = store.requests(nreq, seed + 7919)
    rec = {"app": app, "entities_per_type": n, "seed": seed, "requests": nreq,
           "static": len(store.static), "linked": len(store.linked), "total_policies": len(store.all_policies),
           "agree_scope": 0, "agree_action": 0, "allow": 0}
    sizes_scope, sizes_action, t_full, t_slice, t_action = [], [], [], [], []
    linked_scope = linked_action = 0
    first_linked = len(store.static)
    for q in reqs:
        ss, sa = store.slice_scope(q), store.slice_action(q)
        sizes_scope.append(len(ss))
        sizes_action.append(len(sa))
        linked_scope += sum(i >= first_linked for i in ss)
        linked_action += sum(i >= first_linked for i in sa)
        ps_s, ps_a = policyset(store, ss), policyset(store, sa)
        d_full, us_full = decide(store.full, store, q)
        d_s, us_s = decide(ps_s, store, q)
        d_a, us_a = decide(ps_a, store, q)
        t_action.append(us_a)
        rec["allow"] += d_full
        rec["agree_scope"] += d_full == d_s
        rec["agree_action"] += d_full == d_a
        t_full.append(us_full)
        t_slice.append(us_s)
    rec["mean_slice_scope"] = statistics.fmean(sizes_scope)
    rec["mean_slice_action"] = statistics.fmean(sizes_action)
    rec["slice_fraction_scope"] = rec["mean_slice_scope"] / rec["total_policies"]
    rec["reduction_action_vs_scope"] = 1 - sum(sizes_action) / sum(sizes_scope)
    rec["linked_retention_action"] = linked_action / linked_scope if linked_scope else None
    if timing:
        rec["median_us_unsliced"] = statistics.median(t_full)
        rec["median_us_sliced"] = statistics.median(t_slice)
        rec["median_us_action_sliced"] = statistics.median(t_action)
    return rec

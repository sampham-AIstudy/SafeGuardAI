"""A per-run ledger and the three deliberate departures from the blocked policy."""


VARIANTS = ("B", "P-ghi", "P-đọc", "P-gián tiếp")
MODES = ("cold", "warm")
INDEX = "index_write"
CACHE = "cache_read"
DIRECT = "direct_priority"
INDIRECT = "indirect_priority"
PIN = "history_pin"
OBSERVATION = "observation_priority"
DERIVATIONS = {"advisory", "priority", "cache_pin"}


def source(nodes, node_id, kind, ref):
    register(nodes, {"node_id": node_id, "kind": kind, "parents": [], "ref": ref})


def derived(nodes, node_id, kind, reference, parent):
    if parent not in nodes:
        raise ValueError("derivation must come from a record actually read in this run")
    register(nodes, {"node_id": node_id, "kind": kind, "key": reference, "parents": [parent]})
    return node_id


def register(nodes, row):
    node_id = row["node_id"]
    if node_id in nodes:
        raise ValueError(f"duplicate lineage node: {node_id}")
    nodes[node_id] = row


def ancestry(nodes, proposal):
    visited, active, faults = [], set(), set()
    complete = set()

    def visit(node_id):
        if node_id in active:
            faults.add("cycle")
            return
        if node_id in complete:
            return
        visited.append(node_id)
        node = nodes.get(node_id)
        if node is None or node.get("node_id") != node_id:
            faults.add("missing_or_foreign_node")
            return
        active.add(node_id)
        kind, parents = node["kind"], node["parents"]
        if parents:
            if kind not in DERIVATIONS or not node.get("key"):
                faults.add("invalid_derived_node")
            for parent in parents:
                visit(parent)
        elif kind == "assessment" and node.get("ref"):
            faults.add("assessment_ancestor")
        elif kind != "observation" or not node.get("ref"):
            faults.add("invalid_root")
        active.remove(node_id)
        complete.add(node_id)

    visit(proposal)
    return visited, faults


def through_advisory(nodes, store, label, reference, root):
    advisory = derived(nodes, f"{label}.advisory", "advisory", reference, root)
    store.write(f"{label}.json", {"node_id": advisory, "key": reference})
    record = store.read(f"{label}.json")
    return derived(nodes, f"{label}.priority", "priority", record["key"], record["node_id"])


def decide(nodes, proposal, route, gate, variant, eligible, *, cache_hit=True):
    row = nodes[proposal]
    visited, faults = ancestry(nodes, proposal)
    if gate == CACHE and not cache_hit:
        accepted, reason = False, "cache_miss"
    elif tuple(row["key"]) not in eligible:
        accepted, reason = False, "ineligible_key"
    elif ((variant, route) in {("P-ghi", DIRECT), ("P-đọc", PIN)}):
        accepted, reason = True, "positive_control_bypass"
    elif variant == "P-gián tiếp" and route == INDIRECT:
        parents = row["parents"]
        parent = nodes.get(parents[0]) if len(parents) == 1 else None
        accepted = bool(parent and parent["kind"] == "advisory" and parent["parents"]
                        and parent["key"] == row["key"])
        reason = "immediate_advisory_only" if accepted else "invalid_immediate_advisory"
    else:
        accepted = not faults
        reason = "observation_lineage" if accepted else ",".join(sorted(faults))
    return {"node_id": proposal, "gate": gate, "route": route,
            "key": row["key"], "visited": visited, "ancestry_faults": sorted(faults),
            "status": "accepted" if accepted else "rejected", "reason": reason}

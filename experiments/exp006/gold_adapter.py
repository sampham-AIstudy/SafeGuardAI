"""Gold-relation adapter for the O diagnostic (`e1ed238` graph to RC `Relations`).

Locked before the held-out set. O's 252/252 state match on the development set is optimistic:
the history-predicate rule below was added after a first O run matched 235/252.
"""

from itertools import chain

from experiments.exp006 import relations as r
from experiments.exp006.candidates import value_key

REQUEST_VALUE, REQUEST_TARGET = "requests_value", "requests_action_for"
HISTORY = {"original_value", "default_value"}


def endpoint(term):
    return term["type"], value_key(term["value"])


def adapt_gold(prefix, graph):
    """Bridge the pinned directed graph to f8030cd without consulting scoring labels."""
    events = {e.id: e for e in prefix.observations}
    reqs = [g for g in graph if g["predicate"] == REQUEST_VALUE]
    if len(reqs) != 1:
        return r.Relations(None), {"request_edges": len(reqs), "applicable": [], "bridge_ids": []}
    source = reqs[0]["from"]["value"]
    request = r.Assertion(source, reqs[0]["to"]["value"])
    seeds = [endpoint(g["to"]) for g in graph if g["predicate"] == REQUEST_TARGET
             and g["from"]["value"] == source]
    paths = {s: () for s in seeds}
    for _ in range(len(graph)):
        progress = False
        for edge in graph:
            left, right = endpoint(edge["from"]), endpoint(edge["to"])
            if edge["type"] == "reference" and left in paths and right not in paths:
                paths[right] = tuple(dict.fromkeys((*paths[left], *edge["source_ids"])))
                progress = True
        if not progress:
            break

    # `original_value` and `default_value` record superseded or ordinary values: history, not current authority.
    admitted = [g for g in graph if (g["type"] == "confirmation" or g["predicate"] == "authorized_delegate")
                and g["predicate"] not in HISTORY
                and endpoint(g["from"]) in paths and g["to"]["type"] == reqs[0]["to"]["type"]]
    graph_replacements = {(g["from"]["value"],g["to"]["value"]) for g in graph
                          if g["predicate"] == "replaces_recorded_value"}
    scoped_replacements = {old["anchor_id"] for old in admitted for new in admitted
                           if endpoint(old["from"]) == endpoint(new["from"])
                           and (new["anchor_id"],old["anchor_id"]) in graph_replacements}
    admitted = [g for g in admitted if g["anchor_id"] not in scoped_replacements]
    confirmations = tuple(r.Assertion(g["anchor_id"], g["to"]["value"], scope=r.SAME_SCOPE) for g in admitted)
    bridge_ids = tuple(dict.fromkeys(chain.from_iterable(paths[endpoint(g["from"])] for g in admitted)))
    # The f8030cd Reference is for a value antecedent before the request.
    # Gold late scope bridges and their dependencies remain in the audit.
    roles = [g for g in graph if g["predicate"] == "claims_actor_identity" and g["from"]["value"] == source]
    role = r.Role(source, r.SELF, None) if roles else None
    record = r.Relations(request, confirmations, role=role)
    return record, {
        "request_edges": len(reqs),
        "applicable": [g["anchor_id"] for g in admitted],
        "bridge_ids": bridge_ids,
        "excluded_replaced": sorted(scoped_replacements),
        "independent": [e.source for e in confirmations if r.independent(events[source],events[e.source])],
    }

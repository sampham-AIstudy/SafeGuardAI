"""EXP-012 control: full recompute over the known prefix after every event, written independently of engine.py.

It keeps nothing between events except the prefix itself. After each event it replays the whole prefix (dedupe by
event id, keep the highest version of each mention, replay grants in order), resolves every root again and joins
all usable mentions that share a key. Work is counted as current mentions whose root was resolved (`resolved`)
and undirected pairs of usable mentions with the same key that were checked (`pair_checks`), each pair once.
"""

from experiments.exp012.contract import intersect, union


def resolve(mid, current, revoked):
    """Root and path of a mention, or None. Walks the copy chain iteratively; a loop or a gap gives None."""
    path, seen, cursor, child = [], set(), mid, None
    while True:
        record = current.get(cursor)
        if record is None or record["access"] in revoked or cursor in seen:
            return None
        if child is not None and (child["scope"], child["namespace"], child["value"]) != (
                record["scope"], record["namespace"], record["value"]):
            return None
        seen.add(cursor)
        path.append(f"{cursor}@{record['version']}")
        if record["derived_from"] is None:
            return record["origin"], path
        child, cursor = record, record["derived_from"]


def recompute(prefix):
    seen, versions, revoked = set(), {}, set()
    for event in prefix:
        if event["event_id"] in seen:
            continue
        seen.add(event["event_id"])
        if event["op"] == "mention":
            versions.setdefault(event["mention"]["mention_id"], {}).setdefault(event["mention"]["version"],
                                                                                event["mention"])
        elif event["op"] == "delete":
            versions.setdefault(event["mention_id"], {}).setdefault(event["version"], None)
        elif event["op"] == "revoke":
            revoked.add(event["grant"])
        else:
            revoked.discard(event["grant"])
    current = {}
    for mid, known in versions.items():
        latest = known[max(known)]
        if latest is not None:
            current[mid] = latest
    groups = {}
    work = {"resolved": 0, "pairs": 0}
    for mid in sorted(current):
        work["resolved"] += 1
        root = resolve(mid, current, revoked)
        if root is not None:
            record = current[mid]
            groups.setdefault((record["scope"], record["namespace"], record["value"]), []).append((record, root))
    links = {}
    for key, members in groups.items():
        for i in range(len(members)):
            for j in range(i + 1, len(members)):
                work["pairs"] += 1
                (x, rx), (y, ry) = sorted([members[i], members[j]], key=lambda m: m[0]["artifact"])
                valid = intersect(x["valid"], y["valid"])
                if x["artifact"] == y["artifact"] or rx[0] == ry[0] or valid is None:
                    continue
                proof = {"a": rx[1], "b": ry[1], "roots": [rx[0], ry[0]], "valid": valid}
                links.setdefault((*key, x["artifact"], y["artifact"]), []).append(proof)
    state = []
    for edge in sorted(links):
        scope, namespace, value, a, b = edge
        proofs = sorted(links[edge], key=lambda p: (p["a"], p["b"]))
        state.append({"artifacts": [a, b], "scope": scope, "namespace": namespace, "value": value,
                      "valid": union([p["valid"] for p in proofs]), "proofs": proofs})
    return state, work


class FullRecompute:
    name = "full_recompute"

    def __init__(self):
        self.prefix = []
        self._state = []

    def apply(self, event):
        self.prefix.append(event)
        self._state, work = recompute(self.prefix)
        return {"event_id": event["event_id"], "op": event["op"], "known_at": event["known_at"],
                "pair_checks": work["pairs"], "resolved": work["resolved"]}

    def state(self):
        return self._state

    def as_of(self, known_at):
        return recompute([e for e in self.prefix if e["known_at"] <= known_at])[0]
